import cv2
import numpy as np
import time
import logging
from sensor.counter import Counter, check_oriented_intersection
from collections import namedtuple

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
                 streamer,
                 Tracker_Class,
                 counters_dicts,
                 config):

        self.config = config
        self.streamer = streamer

        self.COUNTERS = tuple([Counter(d,config=config) for d in counters_dicts])
        self.LINES = Counter.pack_lines(self.COUNTERS)
        self.FLOW_G = np.mean([c.flow_g for c in self.COUNTERS],axis=0)

        self.tracker = Tracker_Class(sensor=self, config=config)

        self.counted_infos = []

    def measure(self, acc_dict):

        for track in self.tracker.tracks:
            if track.is_counted:
                continue

            '''
            Check Line Crossings
            self.crossings.shape = (len(counter_lines), count-exit-speed:3)
            '''
            crossings = check_oriented_intersection(self.LINES,track.line_segment)

            for i_c, counter_arr in enumerate(crossings):

                '''Speed Line Crossing'''
                if counter_arr[2]: 
                    track.log_speed_dict[i_c] = self.streamer.frame_i
                    # print(track.label_text, " crossed speed line of counter ", i_c)

                '''Enter line Crossing'''
                if counter_arr[0]:
                    track.log_enter_list += [i_c]
                    # print(track.label_text, " crossed enter line of counter ", i_c)
                
                '''Exit line Crossing'''
                if counter_arr[1]:
                    # print(track.label_text, " crossed exit line of counter ", i_c)
                    if i_c in track.log_enter_list:
                        # print(track.label_text, " being counted by ", i_c)

                        self.do_per_vehicle(track, i_counter=i_c, acc_dict=acc_dict)


    def do_per_vehicle(self, track, i_counter):
        pass

    def get_lane(self, track):
        return self.LANES[track.leaving_lane_i]

    def get_speed_kmph(self, track):
        '''
        Speed

        * After every tracking update, representative point of bbox is transformed
            to warped space where pixels are propotional to meters
        * Warped_point (x,y) is subtrated from previous warped point to get delta_meters
        * Last N delta_meters are stored in a track
        * Median filter is applied to x, y coordinates seperately to find average
        * m/s is converted to kmph

        NOTE:
        * Experimented with applying median filter to r = sqrt(x**2 + y**2)
        * That gives slightly more error than applying median filter to (x,y) seperately

        '''
        deltas_meters = []
        point_warped_prev = None
        point_warped = None
        speed_kmph = 0

        if self.IS_MAPPING:
            for bbox in track.archive[-self.config.NUM_LAST_FRAMES_SPEED:]:
                point_warped_prev = point_warped
                point_warped = cv2.perspectiveTransform(np.float32([[bbox.proj_point[0:2]]]),
                                                        self.MAP_MATRIX)[0]
                if point_warped_prev is None:
                    continue

                delta_warped = (point_warped-point_warped_prev) / \
                    (track.miss_count+1)
                delta_meters = delta_warped/self.config.PIXELS_PER_METER

                deltas_meters += [delta_meters]

            x_delta_meters = np.median(deltas_meters[0])
            y_delta_meters = np.median(deltas_meters[1])

            r_delta_meters = np.sqrt(
                x_delta_meters**2 + y_delta_meters**2)

            speed_ms1s1 = r_delta_meters * self.streamer.TRACKING_FPS  # fractional fps
            speed_kmph = speed_ms1s1 * 3.6

            speed_kmph = int(speed_kmph)

        return speed_kmph

    def get_time_headway_s(self, track, lane):
        '''
        TIME HEADWAY

        * Time elapsed (seconds) between front bumper of previous vehicle
            and front bumper of this vehicle crossing counting line
        * In the same lane
        '''
        time_headway_s = track.timestamp_s - lane.prev_vehicle_timestamp_s
        lane.prev_vehicle_timestamp_s = track.timestamp_s

        return time_headway_s

    def prev_vehicle_type(self, track, lane):
        prev_vehicle_type = lane.prev_vehicle_label_text
        lane.prev_vehicle_label_text = track.label_text

        return prev_vehicle_type

    def get_space_headway_m(self):
        return 0


class Analyzer(Sensor):
    '''
    Get all analytics information from the Sensor. To be used for the service.
    '''

    def __init__(self,
                 streamer,
                 Tracker_Class,
                 counters_dicts,
                 config):

        super().__init__(streamer=streamer,
                         Tracker_Class=Tracker_Class,
                         counters_dicts=counters_dicts,
                         config=config)

    def do_per_vehicle(self, track, i_counter, acc_dict):

        '''
        If blocked classes
        '''
        if track.label_i in self.config.UNTRACKED_CLASSES:
            return
        else:
            label_text = track.label_text

        track.is_counted = True
        counter = self.COUNTERS[i_counter]
        frame_i = self.streamer.frame_i
        timestamp_s = frame_i/self.streamer.VIDEO_FPS

        '''
        Speed
        '''
        is_speed = i_counter in track.log_speed_dict

        if is_speed:
            speed_frame_i = track.log_speed_dict[i_counter]
            frames_taken = frame_i - speed_frame_i
            time_taken_s = frames_taken/self.streamer.VIDEO_FPS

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
            time_headway_s = frames_between_vehicles/self.streamer.VIDEO_FPS
            space_headway_m = speed_ms1*time_headway_s if is_speed else 0

        '''
        If debug pack into vehicle dict
        '''       
        if __debug__:
            timestamp_str = time.strftime('%H:%M:%S',
                                        time.gmtime(timestamp_s))
            track.counted_info['type'] = label_text
            track.counted_info['frame_i'] = frame_i
            track.counted_info['timestamp'] = timestamp_str
            track.counted_info['counter'] = counter.label
            track.counted_info['speed_kmph'] = speed_kmph
            track.counted_info['prev_vehicle_type'] = counter.prev_vehicle_label_text
            track.counted_info['time_headway_s'] = round(time_headway_s,2)
            track.counted_info['space_headway_m'] = round(space_headway_m)
            
            self.counted_infos += [track.counted_info]
        
        '''
        Accumulate into frame dict
        '''
        acc_dict[counter.label][label_text]['count'] += 1
        acc_dict[counter.label][label_text]['speed_avg_kmph'] += speed_kmph
        acc_dict[counter.label][label_text]['time_headway_avg_s'] += time_headway_s
        acc_dict[counter.label][label_text]['space_headway_avg_m'] += space_headway_m

        '''
        Update counter
        '''
        counter.prev_vehicle_label_text = label_text
        counter.prev_vehicle_frame_i = frame_i
        counter.type_counts[track.label_i] += 1
