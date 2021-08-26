from algorithm.iou_tracker import IOU_Tracker
import cv2
import numpy as np
import time
from .counter import Counter, check_oriented_intersection

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Sensor:
    '''
    Implements functionality to measure all kinds of details about each vehicle independantly.

    Methods:
        - do_per_vehicle:
            to be overidden in a subclass to perform a subset of possible measurements 
            and further actions (like write to a database) for a leaving vehicle
        - measure:
            built in method, applies do_per_vehicle() for each leaving vehicle
    '''

    def __init__(self,
                 counters_dict,
                 output,
                 classes_i,
                 COUNTER_FRAMES,
                 VIDEO_FPS,
                 config):

        self.config = config
        self.classes_i = classes_i

        self.COUNTERS = tuple([Counter(label=l, counter_config=d, config=config) for l,d in counters_dict.items()])
        self.LINES = Counter.pack_lines(self.COUNTERS)

        self.tracker = IOU_Tracker(classes_i=classes_i, config=config)

        self.output = output
        self.COUNTER_FRAMES = COUNTER_FRAMES
        self.VIDEO_FPS = VIDEO_FPS

        self.timestamp_str = "00:00:00"

    def update_counters(self, counters_dict):
        '''
        Do not update if set(labels) dont exactly match (handled outside)
        '''

        for counter in self.COUNTERS:
            for label, d in counters_dict.items():
                if counter.label == label:
                    counter.update(d)
        self.LINES = Counter.pack_lines(self.COUNTERS)

    def measure(self, acc_dict, frame_i):

        for track in self.tracker.tracks:
            '''
            Check Line Crossings
            self.crossings.shape = (len(counter_lines), count-exit-speed:3)
            '''
            crossings = check_oriented_intersection(self.LINES,track.line_segment)

            for i_c, counter_arr in enumerate(crossings):

                '''Speed Line Crossing'''
                if counter_arr[2]: 
                    track.log_speed_dict[i_c] = frame_i
                    # print(track.label_text, " crossed speed line of counter ", i_c)

                '''Enter line Crossing'''
                if counter_arr[0]:
                    track.log_enter_list += [i_c]
                    # print(track.label_text, " crossed enter line of counter ", i_c, 'frame_i', frame_i)
                
                '''Exit line Crossing'''
                if counter_arr[1]:
                    # print(track.label_text, " crossed exit line of counter ", i_c)
                    if (i_c in track.log_enter_list) and (i_c not in track.log_exit_list):
                        # print(track.label_text, " being counted by ", i_c)

                        self.do_per_vehicle(track, i_counter=i_c, acc_dict=acc_dict, frame_i=frame_i)

    def do_per_vehicle(self, track, i_counter, acc_dict, frame_i):

        label_text = track.label_text

        counter = self.COUNTERS[i_counter]
        track.log_exit_list += [i_counter]
        counter.frames_after_count = self.COUNTER_FRAMES

        frame_i = frame_i
        timestamp_s = frame_i/self.VIDEO_FPS

        '''
        Speed
        '''
        is_speed = i_counter in track.log_speed_dict

        if is_speed:
            speed_frame_i = track.log_speed_dict[i_counter]
            frames_taken = frame_i - speed_frame_i
            time_taken_s = frames_taken/self.VIDEO_FPS

            speed_ms1 = counter.speed_distance/time_taken_s
            speed_kmph = round(speed_ms1 * 3600/1000,1)

        else:
            speed_kmph = 0

        '''
        Headway
        '''
        if counter.prev_vehicle_label_text == '':
            time_headway_s  = 0 
            space_headway_m = 0
        else:
            frames_between_vehicles = frame_i - counter.prev_vehicle_frame_i
            time_headway_s = frames_between_vehicles/self.VIDEO_FPS
            space_headway_m = speed_ms1*time_headway_s if is_speed else 0

        '''
        Pack into vehicle dict
        '''       
        self.timestamp_str = time.strftime('%H:%M:%S',
                                    time.gmtime(timestamp_s))
        
        track.counted_info["vehicle_class"] = label_text
        track.counted_info["frame_i"] = frame_i
        track.counted_info["timestamp"] = self.timestamp_str
        track.counted_info["counter"] = counter.label
        track.counted_info["speed_kmph"] = speed_kmph
        track.counted_info["prev_vehicle_class"] = counter.prev_vehicle_label_text
        track.counted_info["time_headway_s"] = round(time_headway_s,2)
        track.counted_info["space_headway_m"] = round(space_headway_m)

        self.output.add_vehicle_info(track.counted_info)
        
        '''
        Accumulate into frame dict
        '''
        if track.label_i not in self.classes_i:
            return

        counter_label_i = self.classes_i.index(track.label_i)
        acc_dict[counter.label]['counts'][counter_label_i] += 1
        acc_dict[counter.label]['sum_speed_kmph'].value += speed_kmph
        acc_dict[counter.label]['sum_time_headway_s'].value += time_headway_s
        acc_dict[counter.label]['sum_space_headway_m'].value += space_headway_m

        '''
        Update counter
        '''
        counter.prev_vehicle_label_text = label_text
        counter.prev_vehicle_frame_i = frame_i
        counter.type_counts[counter_label_i] += 1
