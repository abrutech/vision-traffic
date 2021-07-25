import copy
import numpy as np
import cv2
from multiprocessing import RawArray, RawValue, Event, Lock, Pipe
import logging
from collections import namedtuple

from .drawing import Drawing

Data = namedtuple('Data', 'all_time interval frame')

class Back_Stream:
    def __init__(self):
        
        self.e_valid_raw = Event()
        self.e_valid_processed = Event()
        self.e_valid_raw.set() # when api needs frame, clear(). process will set()
        self.e_valid_processed.set()

        self.raw_out, self.raw_in = Pipe(duplex=False)
        self.processed_out, self.processed_in = Pipe(duplex=False)
    
    def request_frame(self):
        self.e_valid_raw.clear()
        self.e_valid_processed.clear()

    def draw_if_needed(self, bboxes, tracks, counters, config):
        '''
        Needs to be run from within second process
        - bboxes, tracks, counters...etc are owned by second process
        - hence needs two pipes. 
            1. To take raw frame from first process
            2. To send processed frame to main process (api call)
        '''
        if self.e_valid_processed.is_set():
            return # frame not needed
        
        logging.debug("e_valid_processed is clear. waiting for raw")
        frame = self.raw_out.recv()
        logging.debug("got raw")

        if frame is not None:
            frame = Drawing.draw_all(
                    frame=frame,
                    bboxes=bboxes,
                    tracks=tracks,
                    counters=counters,
                    size_wh=np.array(config.WH_SHOW),
                    line_thickness=config.LINE_THICKNESS,
                    config=config)

        logging.debug("sending processed")
        self.processed_in.send(frame)

        logging.debug("setting e_valid_processed")
        self.e_valid_processed.set()

    def yield_frame(self, quality, filetype):

        while True:
            logging.debug("requesting back frame")
            self.request_frame()

            logging.debug("waiting for processed frame")
            frame = self.processed_out.recv()
            logging.debug("got processed frame")

            if frame is None:
                return

            cv2_filetype_q = int(getattr(cv2,f'IMWRITE_{filetype.upper()}_QUALITY'))
            result, encimg = cv2.imencode(f'.{filetype}', frame, [cv2_filetype_q, quality])

            response = (b'--frame\r\n'
                        b'Content-Type: image/' + filetype.encode() + b'\r\n'
                        b'Content-Length: ' + str(len(encimg)).encode() + b'\r\n'
                        b'\r\n'+ bytearray(encimg) + b'\r\n')
            yield response

class Data_Dict:
    def __init__(self,counter_labels,class_labels):

        self.lock = Lock()
        self.num_classes = len(class_labels)

        '''
        Dictionary of raw, shared memory
        '''
        self._d = {
                c: {
                    'counts': RawArray('i', self.num_classes),
                    'sum_speed_kmph': RawValue('f'),
                    'sum_time_headway_s': RawValue('f'),
                    'sum_space_headway_m': RawValue('f')
                } for c in counter_labels
            }
        
        '''
        Not thread safe. Access from outer process only
        '''
        self._avg_template = {
                c: {
                    'counts': [0]*self.num_classes,
                    'avg_speed_kmph': 0,
                    'avg_time_headway_s': 0,
                    'avg_space_headway_m': 0
                } for c in counter_labels
            }

        self._avg = copy.deepcopy(self._avg_template)
        self.reset_d()
    
    def reset_d(self):
        '''
        To be accessed from within owner process
        '''
        with self.lock:
            for c in self._d:
                for key in self._d[c]:
                    if key == 'counts':
                        raw_arr = self._d[c][key]
                        for i in range(self.num_classes):
                            raw_arr[i] = 0
                    else:
                        self._d[c][key].value = 0

    def accumulate(self, other):
        '''
        To be accessed from within owner process
        '''

        with self.lock:
            for c in self._d:
                for key in self._d[c]:
                    if key == 'counts':
                        raw_arr_1 = self._d[c][key]
                        raw_arr_2 = other._d[c][key]
                        for i in range(self.num_classes):
                            raw_arr_1[i] = raw_arr_1[i] + raw_arr_2[i]
                    else:
                        self._d[c][key].value += other._d[c][key].value

    @property
    def avg(self):
        '''
        To be accessed from within main process
        '''
        with self.lock:
            for c in self._d:
                sum_count = np.sum(np.frombuffer(self._d[c]['counts'],np.int))
                if sum_count:
                    self._avg[c]['counts'] = np.frombuffer(self._d[c]['counts'],np.int).tolist()
                    self._avg[c]['avg_speed_kmph'] = round(self._d[c]['sum_speed_kmph'].value / sum_count,1)
                    self._avg[c]['avg_time_headway_s'] = round(self._d[c]['sum_time_headway_s'].value / sum_count,2)
                    self._avg[c]['avg_space_headway_m'] = round(self._d[c]['sum_space_headway_m'].value / sum_count,2)

        return self._avg

    @property
    def zeroless(self):
        '''
        Print non zero values of all time count dictionary
        '''
        with self.lock:
            zeroless = {}
            for c in self._d:
                dc = {}
                for key in self._d[c]:
                    dc['counts'] = np.frombuffer(self._d[c]['counts'],np.int)
                    if key != 'counts':
                        if self._d[c][key].value != 0:
                            dc[key] = self._d[c][key].value
                if dc != {}:
                    zeroless[c] = dc
        return zeroless