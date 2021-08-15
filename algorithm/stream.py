__author__ = "Abarajithan G"
__copyright__ = "Copyright 2021"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Production"

import pprint
from multiprocessing import Process, Pipe, Event

from pydantic import BaseModel
from typing import List, Dict
from enum import Enum, auto

from .sensor import Sensor
from .streamers import stream_predict_wrapper
from .output import Output
from .profiling import profile
from .out_data import Data_Dict, Back_Stream, Data
from .counter import Counter_Config

class Stream_Config(BaseModel):
    classes: List[str]
    interval_mins: float
    counters: Dict[str, Counter_Config]

class Session_Status(Enum):
    WAITING = auto()
    RUNNING = auto()
    DONE = auto()


class Stream:
    def __init__(self, label, info, user_email, sid, is_server, config):

        self.label = label
        self.status = Session_Status.WAITING
        self.info = info
        self.user_email = user_email
        self.sid = sid
        self.is_server = is_server
        self.config = config

        self.counter_labels = []
        self.classes = []
        self.classes_i = []
        self.interval_mins = None
        self.sensor = None

        self.cnn = None
        self.back_stream = Back_Stream()

        self.counters_config_dict : Dict[str, Counter_Config] = {}
        self.e_counters_valid = Event()
        self.out_counters, self.in_counters = Pipe(duplex=False)

    def set_config(self, stream_config):

        self.classes = stream_config.classes
        self.classes_i = [i for i, label in enumerate(self.config.LABELS) if label in self.classes]
        self.interval_mins = stream_config.interval_mins

        self.counters_config_dict = stream_config.counters

        output = Output(stream_label= self.label,
                        USER_EMAIL= self.user_email,
                        SESSION_ID= self.sid,
                        COUNTER_LABELS= self.counters_config_dict.keys(),
                        VEHICLE_LABELS= self.classes,
                        INTERVAL_FRAMES= self.info['VIDEO_FPS'] * self.interval_mins * 60,
                        INTERVAL_MINS= self.interval_mins,
                        TRACKING_FPS= self.info['TRACKING_FPS'],
                        config=self.config)

        self.sensor = Sensor(counters_dict=self.counters_config_dict,
                            output=output,
                            classes_i=self.classes_i,
                            COUNTER_FRAMES=self.info['COUNTER_FRAMES'],
                            VIDEO_FPS=self.info['VIDEO_FPS'],
                            config=self.config)

        self.counter_labels = self.counters_config_dict.keys()
        self.e_counters_valid.set()

    def update_counters_config(self, counters_dict):
        if set(counters_dict.keys()) != set([counter.label for counter in self.sensor.COUNTERS]):
            return "Error: Can only update the points & speed distance. All counters should be provided"
        
        self.in_counters.send(counters_dict)
        self.e_counters_valid.clear()
        self.e_counters_valid.wait()

        self.counters_config_dict = counters_dict
        return "OK"

    def start_analyze(self):

        self.data = Data(
            all_time= Data_Dict(counter_labels=self.counter_labels, class_labels=self.classes),
            frame= Data_Dict(counter_labels=self.counter_labels, class_labels=self.classes),
            interval= Data_Dict(counter_labels=self.counter_labels, class_labels=self.classes),
        )
        
        self.out_bboxes, self.in_bboxes = Pipe(duplex=False)
        self.e_done_output_setup = Event()

        self.p_analyze = Process(
            target=analyze_wrapper, 
            kwargs={
                'sensor': self.sensor, 
                'out_bboxes': self.out_bboxes, 
                'data': self.data,
                'back_stream': self.back_stream, 
                'e_counters_valid': self.e_counters_valid, 
                'e_done_output_setup': self.e_done_output_setup,
                'out_counters': self.out_counters, 
                'is_server': self.is_server,
                'config': self.config
                })
        
        self.p_analyze.start()

    def start_predict(self):

        self.p_predict = Process(
            target=stream_predict_wrapper,
            kwargs= {
                'stream_info': self.info, 
                'config': self.config, 
                'in_bboxes': self.in_bboxes, 
                'back_stream': self.back_stream
                })

        self.e_done_output_setup.wait()
        self.p_predict.start()
        self.status = Session_Status.RUNNING

    def join(self):
        self.p_predict.join()
        self.p_analyze.join()
        self.status = Session_Status.DONE


def analyze_wrapper(*args, **kwargs):
    analyze(*args, **kwargs)

@profile
def analyze(
    sensor, 
    out_bboxes, 
    data, 
    back_stream, 
    e_counters_valid, 
    e_done_output_setup,
    out_counters, 
    is_server,
    config
    ):

    '''
    Setup output
        - Google sheets & videowriter cannot be serialized and passed into process
        - Hence, need to create them inside the process
    '''
    sensor.output.setup()
    e_done_output_setup.set()

    while True:
        recv = out_bboxes.recv()

        if recv is None:
            break
        else:
            frame_i, bboxes = recv

        '''
        Update counters if needed
        '''
        if not e_counters_valid.is_set():
            sensor.update_counters(out_counters.recv())
            e_counters_valid.set()
        
        sensor.tracker.track(bboxes=bboxes)
        data.frame.reset_d()

        with data.frame.lock:
            sensor.measure(acc_dict=data.frame._d, frame_i=frame_i)

        '''
        Accumulate counts
        '''
        if not frame_i % sensor.output.INTERVAL_FRAMES:
            sensor.output.send_interval_info(data.interval.avg, sensor.timestamp_str)
            data.interval.reset_d()

        data.all_time.accumulate(data.frame)
        data.interval.accumulate(data.frame)  

        if __debug__ and not is_server:
            back_stream.request_frame()

        '''
        Prepare visual frame if needed
        '''
        back_stream.draw_if_needed(
            bboxes=bboxes,
            tracks=sensor.tracker.tracks,
            counters=sensor.COUNTERS,
            config=config
            )

        if __debug__ and not is_server:
            frame = back_stream.processed_out.recv()
            if config.SAVE_TRACKING_VIDEO and frame is not None:
                sensor.output.video_writer.write(frame)
                sensor.output.save_count += 1

        if __debug__:
            pprint.pprint(data.all_time.zeroless)
    
    '''
    Cleanup
    '''
    sensor.output.add_vehicle_info(flush=True)
    sensor.output.send_interval_info(data.interval.avg, sensor.timestamp_str)