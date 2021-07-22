import copy
import numpy as np
import cv2
from multiprocessing import RawArray, RawValue, Event, Lock, Pipe
from .drawing import Drawing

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
        frame = self.raw_out.recv()
        if frame is not None:
            frame = Drawing.draw_all(
                    frame=frame,
                    bboxes=bboxes,
                    tracks=tracks,
                    counters=counters,
                    size_wh=config.WH_SHOW,
                    line_thickness=config.LINE_THICKNESS,
                    config=config)
        self.processed_in.send(frame)
        self.e_valid_processed.set()

    def yield_frame(self, quality, filetype):
        while True:
            self.request_frame()        
            frame = self.processed_out.recv()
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
    def __init__(self,labels_sc,class_labels):

        self.lock = Lock()
        self.num_classes = len(class_labels)

        '''
        Dictionary of raw, shared memory
        '''
        self._d = {
                s: {
                    c: {
                        'counts': RawArray('i', self.num_classes),
                        'sum_speed_kmph': RawValue('f'),
                        'sum_time_headway_s': RawValue('f'),
                        'sum_space_headway_m': RawValue('f')
                    } for c in counter_labels
            } for s, counter_labels in labels_sc.items()}
        
        '''
        Not thread safe. Access from outer process only
        '''
        self._avg_template = {
                s: {
                    c: {
                        'counts': [0]*self.num_classes,
                        'avg_speed_kmph': 0,
                        'avg_time_headway_s': 0,
                        'avg_space_headway_m': 0
                    } for c in counter_labels
            } for s, counter_labels in labels_sc.items()}

        self._avg = copy.deepcopy(self._avg_template)
        self.reset_d()
    
    def reset_d(self):
        '''
        To be accessed from within owner process
        '''
        with self.lock:
            for s in self._d:
                for c in self._d[s]:
                    for key in self._d[s][c]:
                        if key == 'counts':
                            raw_arr = self._d[s][c][key]
                            for i in range(self.num_classes):
                                raw_arr[i] = 0
                        else:
                            self._d[s][c][key].value = 0

    def __iadd__(self, other):
        '''
        To be accessed from within owner process
        '''

        with self.lock:
            for s in self._d:
                for c in self._d[s]:
                    for key in self._d[s][c]:
                        if key == 'counts':
                            raw_arr_1 = self._d[s][c][key]
                            raw_arr_2 = other._d[s][c][key]
                            for i in range(self.num_classes):
                                raw_arr_1[i] = raw_arr_1[i] + raw_arr_2[i]
                        else:
                            self._d[s][c][key].value += other._d[s][c][key].value
        return self

    @property
    def avg(self):
        '''
        To be accessed from within main process
        '''
        with self.lock:
            for s in self._d:
                for c in self._d[s]:
                    sum_count = np.sum(np.frombuffer(self._d[s][c]['counts'],np.int))
                    if sum_count:
                        self._avg[s][c]['counts'] = np.frombuffer(self._d[s][c]['counts'],np.int).tolist()
                        self._avg[s][c]['avg_speed_kmph'] = round(self._d[s][c]['sum_speed_kmph'].value / sum_count,1)
                        self._avg[s][c]['avg_time_headway_s'] = round(self._d[s][c]['sum_time_headway_s'].value / sum_count,2)
                        self._avg[s][c]['avg_space_headway_m'] = round(self._d[s][c]['sum_space_headway_m'].value / sum_count,2)

        return self._avg

    @property
    def zeroless(self):
        '''
        Print non zero values of all time count dictionary
        '''
        with self.lock:
            zeroless = {}
            for s in self._d:
                ds = {}
                for c in self._d[s]:
                    dsc = {}
                    for key in self._d[s][c]:
                        dsc['counts'] = self._d[s][c]['counts']
                        if key != 'counts':
                            if self._d[s][c][key].value != 0:
                                dsc[key] = self._d[s][c][key].value
                    if dsc != {}:
                        ds[c] = dsc
                if ds != {}:
                    zeroless[s] = ds
        return zeroless