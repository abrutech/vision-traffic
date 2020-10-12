import cv2
import numpy as np
import time
import logging
from other.traffic_models import Lane
from collections import namedtuple

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Sensor:
    '''
    Implements functionality to measure all kinds of details about each vehicle independantly.

    Methods:
        - calibrate: 
            run at __init__, processes user parameters for a stream (perpsective matrix, line vectors...)
        - do_per_vehicle:
            to be overidden in a subclass to perform a subset of possible measurements 
            and further actions (like write to a database) for a leaving vehicle
        - measure:
            built in method, applies do_per_vehicle() for each leaving vehicle
    '''

    def __init__(self,
                 streamer,
                 Tracker_Class,
                 config):

        self.config = config
        self.streamer = streamer
        self.calibrate(streamer.STREAM_CONFIG_DICT)
        self.tracker = Tracker_Class(sensor=self, config=config)
        self.Vehicle_Analytics = namedtuple('Vehicle_Analytics',
                                            ['frame', 'timestamp', 'type', 'lane', 'speed',
                                             'prev_vehicle_type', 'time_headway', 'space_headway'])

    def calibrate(self, STREAM_CONFIG_DICT):
        '''
        Parse JSON dictionary, calculate calibration paramters
        '''
        d = STREAM_CONFIG_DICT

        '''
        1. FLOW_DIRECTION
        '''

        FLOW_DIRECTION_POINTS = np.array([d['flow_direction']['from_point'],
                                          d['flow_direction']['to_point']])
        vector = FLOW_DIRECTION_POINTS[1] - FLOW_DIRECTION_POINTS[0]
        self.FLOW_DIRECTION = vector / np.linalg.norm(vector)

        '''
        2. LANES

        * Convert and save all Lane line limits into projective cross product form
        * Make sure all lines have same orientation
            - Else, lane classification will not work
            - Take a dot product with point (-1,-1)
            - Make sure (-1,-1) lies on negative side of all lines
            - If not, flip that line
        '''

        self.LANES = [Lane(label=lane['label'],
                           line_points=lane['line_points'],
                           type_counts=len(self.config.LABELS) * [0])
                      for lane in d['lanes']]
        self.LANE_LABELS = [lane.label for lane in self.LANES]

        lane_lines = np.array(list([lane.line_points for lane in self.LANES]))
        # (lanes, lines, points, coords=2)
        assert lane_lines.ndim == 4
        num_lanes, num_lines, num_points, num_coords = lane_lines.shape
        assert num_coords == 2

        ones = np.ones((num_lanes, num_lines, num_points, 1))
        proj_line_points = np.concatenate([lane_lines, ones], axis=-1)
        # (lanes, lines, points, coords=3)

        proj_lines = np.cross(proj_line_points[:, :, 0, :],
                              proj_line_points[:, :, 1, :],
                              axis=-1)
        # (lanes, lines, coords=3)

        orientation = np.einsum('aic,c->ai', proj_lines, [-1, -1, 1])
        proj_lines[orientation > 0] *= -1

        self.PROJ_LANE_LINES = proj_lines

        '''
        3. COUNTING_LINES

        * Convert counting lines to projective lines
        * Offset them inwards
        * Store COUNTING_LANE_LINES (that configure which lanes are counted for each line)

        '''
        COUNTING_LINES_DICT = d['counting_lines']

        proj_counting_lines = []
        self.COUNTING_LINE_LANES = []

        for line in COUNTING_LINES_DICT:
            p1, p2 = line['line_points']

            p1 = np.concatenate([np.array(list(p1)), np.array([1])], axis=0)
            p2 = np.concatenate([np.array(list(p2)), np.array([1])], axis=0)

            cross = np.cross(p1, p2)

            '''
            Point (x=0.5, y = 7/8) is assumed to be always on the road.
            For a vehicle that hasn't left, we take the dot product < 0
            When vehicle leaves, dot product > 0
            '''
            if np.dot(cross, self.config.COUNT_DIR_CHECK_POINT) > 0:
                cross = -1 * cross

            proj_counting_lines += [cross]

            self.COUNTING_LINE_LANES += [[self.config.LANE_LABELS.index(lane_label)
                                          for lane_label in line['lane_labels']]]

        self.PROJ_COUNTING_LINES = np.array(proj_counting_lines)

        a = self.PROJ_COUNTING_LINES[:, 0]
        b = self.PROJ_COUNTING_LINES[:, 1]
        c = self.PROJ_COUNTING_LINES[:, 2]

        c_offset = c + self.config.START_TRACK_OFFSET/2 * np.sqrt(a**2 + b**2)
        self.PROJ_COUNTING_LINES[:, 2] = c_offset

        '''
        4. START_TRACK_LINES

        * Move the counting lines by an offset (say 1/10) 'inwards'
        * Distance d between two lines (a,b,c1) and (a,b,c2) is given by d = |c1-c2|/sqrt(a^2+b^2)

        * Say counting line is    (a, b, c)
        * Line after offset by d: (a, b, c + d * sqrt(a^2+b^2))

        * NOTE:
            - c + => moving inwards. Since any point inwards gives dot < 0
            - c - => moving outwards
        '''

        c_new = c + self.config.START_TRACK_OFFSET * np.sqrt(a**2 + b**2)

        self.PROJ_START_TRACK_LINES = self.PROJ_COUNTING_LINES.copy()
        self.PROJ_START_TRACK_LINES[:, 2] = c_new

        '''
        5. DISTANCE MAPPING CALIBRATIONS
        '''

        self.IS_MAPPING = d['is_mapping']
        self.POINTS_IN = []

        if self.IS_MAPPING:
            self.W_ROAD_METERS = d['rectangle_meters']['width']
            self.H_ROAD_METERS = d['rectangle_meters']['height']

            self.POINTS_IN += [d['quadrangle']['top_left']]
            self.POINTS_IN += [d['quadrangle']['top_right']]
            self.POINTS_IN += [d['quadrangle']
                               ['bottom_right']]
            self.POINTS_IN += [d['quadrangle']['bottom_left']]
            self.POINTS_IN = np.float32(self.POINTS_IN)

            '''
            5.1. MAP_MATRIX

            * Calculate Perspective Matrix for Distance Mapping
            '''
            points_meters = np.float32([
                [0, 0],
                [self.W_ROAD_METERS, 0],
                [self.W_ROAD_METERS, self.H_ROAD_METERS],
                [0, self.H_ROAD_METERS]])
            points_warped = points_meters * self.config.PIXELS_PER_METER

            self.MAP_MATRIX = cv2.getPerspectiveTransform(self.POINTS_IN,
                                                          points_warped)

            '''
            5.2. WARP_MATRIX

            * Calculate Matrix to warp an image for debugging
            '''
            points_show = self.POINTS_IN * np.float32([self.config.W_SHOW,
                                                       self.config.H_SHOW])
            warp_perspective_matrix = cv2.getPerspectiveTransform(points_show,
                                                                  points_warped)
            w_road = self.W_ROAD_METERS * self.config.PIXELS_PER_METER
            h_road = self.H_ROAD_METERS * self.config.PIXELS_PER_METER

            x_offset = int(w_road * 1)
            y_offset = int(h_road * 6.5)

            T = np.array([[1, 0, x_offset], [0, 1, y_offset], [0, 0, 1]])

            self.WARP_MATRIX = np.dot(T, warp_perspective_matrix)

            self.W_WARPED = int(w_road * 3)
            self.H_WARPED = int(h_road * 8)

    def measure(self):
        for track in self.tracker.tracks_leaving:
            if track.left_count > self.config.GHOST_BOX_DURATIONS_FRAMES[track.label_i]:
                '''Hold ghost tracks to prevent double counting'''
                self.tracker.tracks_leaving.remove(track)
                continue

            elif track.left_count == 0:
                self.do_per_vehicle(track)

            track.left_count += 1

    def do_per_vehicle(self, track):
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

            speed_ms1 = r_delta_meters * self.streamer.TRACKING_FPS  # fractional fps
            speed_kmph = speed_ms1 * 3.6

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
                 config):

        super().__init__(streamer=streamer,
                         Tracker_Class=Tracker_Class,
                         config=config)

    def do_per_vehicle(self, track):
        '''
        Overidden from superclass
        '''

        track.frame_i = self.streamer.frame_i
        track.timestamp_s = self.streamer.frame_i / self.streamer.VIDEO_FPS

        lane = self.get_lane(track)
        lane.type_counts[track.label_i] += 1

        '''
        Pack the data and show it
        '''
        timestamp_str = time.strftime('%H:%M:%S',
                                      time.gmtime(track.timestamp_s))

        vehicle_analytics = self.Vehicle_Analytics(
            frame=track.frame_i,
            timestamp=timestamp_str,
            type=track.label_text,
            lane=lane.label,
            speed=self.get_speed_kmph(track),
            prev_vehicle_type=self.prev_vehicle_type(track, lane),
            time_headway=self.get_time_headway_s(track, lane),
            space_headway=self.get_space_headway_m())

        if __debug__:
            text = '\n'
            text += vehicle_analytics.type.upper() + '\n'
            text += '------------------------------\n'
            text += f'Lane             :  {vehicle_analytics.lane}\n'
            text += f'Speed            :  {vehicle_analytics.speed} km/h\n'
            text += f'Time Headway     :  {vehicle_analytics.time_headway:.1f} s\n'
            text += f'Previous Vehicle :  {vehicle_analytics.prev_vehicle_type.upper()}\n'
            text += f'Frame            :  {vehicle_analytics.frame}\n'
            text += f'Timestamp        :  {vehicle_analytics.timestamp}\n'

            logging.info(text)
