__author__ = "Abarajithan G"
__copyright__ = "Copyright 2021"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Production"

import pprint
from multiprocessing import Process, Pipe, Event, Manager
from ctypes import c_char_p

from .sensor import Sensor
from .streamers import stream_predict_wrapper
from .output import Output
from .profiling import profile
from .out_data import Data_Dict, Back_Stream


class Stream:
    def __init__(self, label, info, user_email, sid, is_server, config):

        self.label = label
        self.info = info
        self.user_email = user_email
        self.sid = sid
        self.is_server = is_server
        self.config = config

        self.classes = None
        self.classes_i = None
        self.interval_mins = None
        self.sensor = None

        self.cnn = None
        self.back_stream = Back_Stream()

        self.e_counters_valid = Event()
        self.out_counters, self.in_counters = Pipe(duplex=False)
        # self.visual_out = {'frame':None, 'bboxes':None, 'tracks':None, 'counters':None, 'stream_label':None, 'video_writer': None, 'config' : None }

    def set_config(self, config_dict):

        self.classes = config_dict['classes']
        self.classes_i = [i for i, label in enumerate(self.config.LABELS) if label in self.classes]
        self.interval_mins = config_dict['interval_mins']

        counters_dict = config_dict['counters']

        output = Output(stream_label= self.label,
                        USER_EMAIL= self.user_email,
                        SESSION_ID= self.sid,
                        COUNTER_LABELS= counters_dict.keys(),
                        VEHICLE_LABELS= self.classes,
                        INTERVAL_FRAMES= self.info['VIDEO_FPS'] * self.interval_mins * 60,
                        INTERVAL_MINS= self.interval_mins,
                        TRACKING_FPS= self.info['TRACKING_FPS'],
                        config=self.config)

        self.sensor = Sensor(counters_dict=counters_dict,
                            output=output,
                            classes_i=self.classes_i,
                            COUNTER_FRAMES=self.info['COUNTER_FRAMES'],
                            VIDEO_FPS=self.info['VIDEO_FPS'],
                            config=self.config)

        self.counter_labels = counters_dict.keys()
        self.e_counters_valid.set()

    def update_counters_config(self, counters_dict):
        if set(counters_dict.keys()) != set([counter.label for counter in self.sensor.COUNTERS]):
            return "Error: Can only update the points & speed distance. All counters should be provided"
        
        self.in_counters.send(counters_dict)
        self.e_counters_valid.clear()
        self.e_counters_valid.wait()
        return "OK"

    def start(self):
        info_frame = Data_Dict(counter_labels=self.counter_labels, class_labels=self.classes)
        self.info_interval = Data_Dict(counter_labels=self.counter_labels, class_labels=self.classes)
        self.info_all_time = Data_Dict(counter_labels=self.counter_labels, class_labels=self.classes)
        
        '''
        Setup subprocesses and pipes
        '''
        out_bboxes, in_bboxes = Pipe(duplex=False)

        self.p_predict = Process(
            target=stream_predict_wrapper,
            kwargs= {
                'stream_info': self.info, 
                'config': self.config, 
                'in_bboxes': in_bboxes, 
                'back_stream': self.back_stream
                })

        self.e_done_output_setup = Event()

        self.p_analyze = Process(
            target=analyze_wrapper, 
            kwargs={
                'sensor': self.sensor, 
                'out_bboxes': out_bboxes, 
                'info_frame': info_frame, 
                'info_interval': self.info_interval, 
                'info_all_time': self.info_all_time, 
                'back_stream': self.back_stream, 
                'e_counters_valid': self.e_counters_valid, 
                'e_done_output_setup': self.e_done_output_setup,
                'out_counters': self.out_counters, 
                'is_server': self.is_server,
                'config': self.config
                })
        
        '''
        Start
        '''
        self.p_analyze.start()
        self.e_done_output_setup.wait()
        self.p_predict.start()

    def join(self):
        self.p_predict.join()
        self.p_analyze.join()


def analyze_wrapper(*args, **kwargs):
    analyze(*args, **kwargs)

@profile
def analyze(
    sensor, 
    out_bboxes, 
    info_frame, 
    info_interval, 
    info_all_time, 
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
        info_frame.reset_d()

        with info_frame.lock:
            sensor.measure(acc_dict=info_frame._d, frame_i=frame_i)

        '''
        Accumulate counts
        '''
        if not frame_i % sensor.output.INTERVAL_FRAMES:
            sensor.output.send_interval_info(info_interval.avg, sensor.timestamp_str)
            info_interval.reset_d()

        info_all_time += info_frame
        info_interval += info_frame  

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
            pprint.pprint(info_all_time.zeroless)
    
    '''
    Cleanup
    '''
    sensor.output.add_vehicle_info(flush=True)
    sensor.output.send_interval_info(info_interval.avg, sensor.timestamp_str)