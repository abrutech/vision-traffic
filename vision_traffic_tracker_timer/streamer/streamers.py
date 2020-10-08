#!/usr/bin/env python
'''
Classes that support video streaming from files and streams.
'''

import os
import cv2
import sys
import numpy as np
import json
import logging
from other.traffic_models import Lane

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Streamer:
    '''
    Base class that defines a streamer (video file / stream)
    Processes information on counting lines, mapping...etc
    '''

    def __init__(self,
                 STREAM_NAME,
                 WIDTH,
                 HEIGHT,
                 VIDEO_FPS,
                 NUM_FRAMES,
                 LANES,
                 COUNTING_LINES_DICT,
                 FLOW_DIRECTION_POINTS,
                 IS_MAPPING,
                 POINTS_IN,
                 W_ROAD_METERS,
                 H_ROAD_METERS,
                 config):

        self.STREAM_NAME = STREAM_NAME
        self.WIDTH = WIDTH
        self.HEIGHT = HEIGHT
        self.VIDEO_FPS = VIDEO_FPS
        self.NUM_FRAMES = NUM_FRAMES

        self.LANES = LANES
        self.COUNTING_LINES_DICT = COUNTING_LINES_DICT
        self.FLOW_DIRECTION_POINTS = FLOW_DIRECTION_POINTS
        self.IS_MAPPING = IS_MAPPING
        self.POINTS_IN = POINTS_IN
        self.W_ROAD_METERS = W_ROAD_METERS
        self.H_ROAD_METERS = H_ROAD_METERS

        self.DETECTION_FPS_FACTOR = int(self.VIDEO_FPS/config.DETECTION_FPS)
        self.TRACKING_FPS_FACTOR = int(self.VIDEO_FPS/config.TRACKING_FPS)
        self.frame_i = -1
        self.video_writer = None

        vector = self.FLOW_DIRECTION_POINTS[1] - self.FLOW_DIRECTION_POINTS[0]
        self.FLOW_DIRECTION = vector / np.linalg.norm(vector)
        self.LANE_LABELS = [lane.name for lane in self.LANES]

        '''
        Convert and save all Lane line limits into projective cross product form
        
        Make sure all lines have same orientation
            - Else, lane classification will not work
            - Take a dot product with point (-1,-1)
            - Make sure (-1,-1) lies on negative side of all lines
            - If not, flip that line
        '''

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
        Convert counting lines to projective lines,
        offset them inwards
        '''

        proj_counting_lines = []
        self.COUNTING_LINE_LANES = []

        for line in self.COUNTING_LINES_DICT:
            p1, p2 = line['line_points']

            p1 = np.concatenate([np.array(list(p1)), np.array([1])], axis=0)
            p2 = np.concatenate([np.array(list(p2)), np.array([1])], axis=0)

            cross = np.cross(p1, p2)

            '''
            Point (x=0.5, y = 7/8) is assumed to be always on the road.
            For a vehicle that hasn't left, we take the dot product < 0
            When vehicle leaves, dot product > 0
            '''
            if np.dot(cross, config.COUNT_DIR_CHECK_POINT) > 0:
                cross = -1 * cross

            proj_counting_lines += [cross]

            self.COUNTING_LINE_LANES += [[config.LANE_LABELS.index(lane_label)
                                          for lane_label in line['lane_labels']]]

        self.PROJ_COUNTING_LINES = np.array(proj_counting_lines)

        a = self.PROJ_COUNTING_LINES[:, 0]
        b = self.PROJ_COUNTING_LINES[:, 1]
        c = self.PROJ_COUNTING_LINES[:, 2]

        c_offset = c + config.START_TRACK_OFFSET/2 * np.sqrt(a**2 + b**2)
        self.PROJ_COUNTING_LINES[:, 2] = c_offset

        '''
        Lines for start tracking

        - Move the counting lines by an offset (say 1/10) 'inwards'
        - Distance d between two lines (a,b,c1) and (a,b,c2) is given by d = |c1-c2|/sqrt(a^2+b^2)

        - Say counting line is    (a, b, c)
        - Line after offset by d: (a, b, c + d * sqrt(a^2+b^2))
        
        - NOTE:
            - c + => moving inwards. Since any point inwards gives dot < 0
            - c - => moving outwards
        '''

        c_new = c + config.START_TRACK_OFFSET * np.sqrt(a**2 + b**2)

        self.PROJ_START_TRACK_LINES = self.PROJ_COUNTING_LINES.copy()
        self.PROJ_START_TRACK_LINES[:, 2] = c_new

        if not self.IS_MAPPING:
            return
        '''
        Calculate Perspective Matrix for Distance Mapping
        '''
        points_in = self.POINTS_IN  # [0,1]
        points_meters = np.float32([
            [0, 0],
            [self.W_ROAD_METERS, 0],
            [self.W_ROAD_METERS, self.H_ROAD_METERS],
            [0, self.H_ROAD_METERS]])
        points_warped = points_meters * config.PIXELS_PER_METER

        self.MAP_MATRIX = cv2.getPerspectiveTransform(points_in,
                                                      points_warped)

        '''
        Calculate Matrix to warp an image for debugging
        '''
        points_show = points_in * np.float32([config.W_SHOW,
                                              config.H_SHOW])
        warp_perspective_matrix = cv2.getPerspectiveTransform(points_show,
                                                              points_warped)
        w_road = self.W_ROAD_METERS * config.PIXELS_PER_METER
        h_road = self.H_ROAD_METERS * config.PIXELS_PER_METER

        x_offset = int(w_road * 1)
        y_offset = int(h_road * 6.5)

        T = np.array([[1, 0, x_offset], [0, 1, y_offset], [0, 0, 1]])

        self.WARP_MATRIX = np.dot(T, warp_perspective_matrix)

        self.W_WARPED = int(w_road * 3)
        self.H_WARPED = int(h_road * 8)

    def get_frame(self):
        pass

    def update_config(self, config):
        config.STREAM_NAME = self.STREAM_NAME
        config.LANES = self.LANES
        config.FLOW_DIRECTION = self.FLOW_DIRECTION
        config.LANE_LABELS = self.LANE_LABELS
        config.PROJ_LANE_LINES = self.PROJ_LANE_LINES
        config.COUNTING_LINE_LANES = self.COUNTING_LINE_LANES
        config.PROJ_COUNTING_LINES = self.PROJ_COUNTING_LINES
        config.PROJ_START_TRACK_LINES = self.PROJ_START_TRACK_LINES
        config.IS_MAPPING = self.IS_MAPPING
        config.MAP_MATRIX = self.MAP_MATRIX
        config.WARP_MATRIX = self.WARP_MATRIX
        config.W_WARPED = self.W_WARPED
        config.H_WARPED = self.H_WARPED


class File_Streamer (Streamer):
    '''
    Reads a video from given path and returns a frame whenever requested. Returns None at the end of video.
    '''

    def __init__(self,
                 FILE_PATH,

                 LANES,
                 COUNTING_LINES_DICT,
                 FLOW_DIRECTION_POINTS,
                 IS_MAPPING,
                 POINTS_IN,
                 W_ROAD_METERS,
                 H_ROAD_METERS,
                 config):

        self.video = cv2.VideoCapture(FILE_PATH)

        super().__init__(STREAM_NAME=os.path.splitext(os.path.basename(FILE_PATH))[0],
                         WIDTH=self.video.get(cv2.CAP_PROP_FRAME_WIDTH),
                         HEIGHT=self.video.get(cv2.CAP_PROP_FRAME_HEIGHT),
                         VIDEO_FPS=self.video.get(cv2.CAP_PROP_FPS),
                         NUM_FRAMES=self.video.get(cv2.CAP_PROP_FRAME_COUNT),

                         LANES=LANES,
                         COUNTING_LINES_DICT=COUNTING_LINES_DICT,
                         FLOW_DIRECTION_POINTS=FLOW_DIRECTION_POINTS,
                         IS_MAPPING=IS_MAPPING,
                         POINTS_IN=POINTS_IN,
                         W_ROAD_METERS=W_ROAD_METERS,
                         H_ROAD_METERS=H_ROAD_METERS,
                         config=config)

    def get_frame(self, config):
        is_detect = False
        is_track = False

        while True:
            self.frame_i += 1
            _, frame = self.video.read()
            is_detect = self.frame_i % self.DETECTION_FPS_FACTOR == 0

            if is_detect:
                is_track = True
            else:
                is_track = self.frame_i % self.TRACKING_FPS_FACTOR == 0

            if is_track:
                break

        return frame, is_detect


class Streams_Manager:
    '''
    Processes the JSON file to get parameters.
    '''

    def __init__(self, config):
        self.streamer = None
        self.stream_i = 0
        self.video_writer = None

        '''
        Setup Streamers from JSON
        '''
        self.streamers = []
        video_config = json.load(open(config.VIDEO_CONFIG_PATH, 'r'))

        for video in video_config['videos']:

            FILE_PATH = video['path']

            LANES = [Lane(name=lane['label'],
                          line_points=lane['line_points'],
                          type_counts=len(config.LABELS) * [0])
                     for lane in video['lanes']]

            COUNTING_LINES_DICT = video['counting_lines']

            FLOW_DIRECTION_POINTS = np.array([video['flow_direction']['from_point'],
                                              video['flow_direction']['to_point']])
            IS_MAPPING = video['is_mapping']

            if IS_MAPPING:
                W_ROAD_METERS = video['rectangle_meters']['width']
                H_ROAD_METERS = video['rectangle_meters']['height']

                POINTS_IN = []
                POINTS_IN += [video['quadrangle']['top_left']]
                POINTS_IN += [video['quadrangle']['top_right']]
                POINTS_IN += [video['quadrangle']['bottom_right']]
                POINTS_IN += [video['quadrangle']['bottom_left']]

                POINTS_IN = np.float32(POINTS_IN)

            else:
                W_ROAD_METERS = None
                H_ROAD_METERS = None
                POINTS_IN = None

            streamer = File_Streamer(FILE_PATH=FILE_PATH,
                                     LANES=LANES,
                                     COUNTING_LINES_DICT=COUNTING_LINES_DICT,
                                     FLOW_DIRECTION_POINTS=FLOW_DIRECTION_POINTS,
                                     IS_MAPPING=IS_MAPPING,
                                     POINTS_IN=POINTS_IN,
                                     W_ROAD_METERS=W_ROAD_METERS,
                                     H_ROAD_METERS=H_ROAD_METERS,
                                     config=config)
            self.streamers += [streamer]

        '''
        Initiate the stream    
        '''
        self.next_stream(config=config)

    def next_stream(self, config):
        self.streamer = self.streamers[self.stream_i]
        self.streamer.update_config(config)
        self.stream_i += 1
        logging.info(f"Starting new video: {config.STREAM_NAME}. " +
                     f"Frame count is {self.streamer.NUM_FRAMES}")

        if config.SAVE_TRACKING_VIDEO:
            if self.streamer.video_writer is not None:
                self.streamer.video_writer.release()

            vw = cv2.VideoWriter(config.LOG_PATH + 'out_' + config.STREAM_NAME + '.avi',
                                 cv2.VideoWriter_fourcc(*'XVID'),
                                 float(config.TRACKING_FPS),  # FPS
                                 (config.W_SHOW, config.H_SHOW))  # Size
            self.streamer.video_writer = vw

        return 0

    def get_frame(self, config):
        return self.streamer.get_frame(config=config)

    def reset(self):
        self.stream_i = 0

    def is_last(self, config):
        return self.stream_i == len(self.streamers)


def extract_frames(video_path, save_path, FPS_FACTOR):
    if not os.path.isfile(video_path):
        print(video_path, ' does not exist')
        return
    if not os.path.isdir(save_path):
        print(save_path, ' does not exist')
        return

    print(video_path, save_path)

    video = cv2.VideoCapture(video_path)
    frame_i = 0
    save_i = 0

    while True:
        _, frame = video.read()
        frame_i += 1

        if frame_i % FPS_FACTOR != 0:
            continue
        if frame is None:
            break
        save_i += 1
        filename = save_path+'debug_'+str(save_i)+'.jpg'
        print(filename)
        cv2.imwrite(filename, frame)
        cv2.imshow('Tracking', frame)
        cv2.waitKey(25)


if __name__ == '__main__':
    try:
        _, video_path, save_path, FPS_FACTOR = sys.argv
    except:
        print('using default paths')
        video_path = '../data/stream_input/e_c.MOV'
        save_path = '../data/log/extract_frames/'
        FPS_FACTOR = 3

    extract_frames(video_path, save_path, FPS_FACTOR)
