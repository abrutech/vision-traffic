#!/usr/bin/env python
'''
Read a set of / single video and supply frame by frame.
'''

import os
import cv2
import sys
import numpy as np
from config import Lane
import json
import sqlite3

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Single_Video_Streamer:
    '''
    Reads a video from given path and returns a frame whenever requested. Returns None at the end of video
    '''

    def __init__(self, file_path, config):
        self.FILE_PATH = file_path

        self.FLOW_DIRECTION_POINTS = None
        self.IS_MAPPING = None
        self.POINTS_IN = None
        self.W_ROAD_METERS = None
        self.H_ROAD_METERS = None

        self.LANES = []
        # [{line_points:[(),()], lane_labels:['','']}, {}]
        self.COUNTING_LINES_DICT = []

        self.filename = os.path.basename(self.FILE_PATH)
        self.video = cv2.VideoCapture(self.FILE_PATH)

        self.num_frames = self.video.get(cv2.CAP_PROP_FRAME_COUNT)
        self.VIDEO_FPS = self.video.get(cv2.CAP_PROP_FPS)
        self.WIDTH = self.video.get(cv2.CAP_PROP_FRAME_WIDTH)
        self.HEIGHT = self.video.get(cv2.CAP_PROP_FRAME_HEIGHT)

        self.frame_i = -1
        self.DETECTION_FPS_FACTOR = int(self.VIDEO_FPS/config.DETECTION_FPS)
        self.TRACKING_FPS_FACTOR = int(self.VIDEO_FPS/config.TRACKING_FPS)
        self.video_writer = None

        self.way_n = None
        for way_n in ('n', 'e', 'w', 's'):
            if way_n in self.filename:
                self.way_n = way_n

    def set_params(self, config):

        config.LANE_LABELS = [lane.name for lane in self.LANES]

        vector = self.FLOW_DIRECTION_POINTS[1] - self.FLOW_DIRECTION_POINTS[0]
        config.FLOW_DIRECTION = vector / np.linalg.norm(vector)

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

        config.PROJ_LANE_LINES = proj_lines

        '''
        Convert counting lines to projective lines,
        offset them inwards
        '''

        proj_counting_lines = []
        config.COUNTING_LINE_LANES = []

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

            config.COUNTING_LINE_LANES += [[config.LANE_LABELS.index(
                lane_label) for lane_label in line['lane_labels']]]

        config.PROJ_COUNTING_LINES = np.array(proj_counting_lines)

        a = config.PROJ_COUNTING_LINES[:, 0]
        b = config.PROJ_COUNTING_LINES[:, 1]
        c = config.PROJ_COUNTING_LINES[:, 2]

        c_offset = c + config.START_TRACK_OFFSET/2 * np.sqrt(a**2 + b**2)
        config.PROJ_COUNTING_LINES[:, 2] = c_offset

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

        config.PROJ_START_TRACK_LINES = config.PROJ_COUNTING_LINES.copy()
        config.PROJ_START_TRACK_LINES[:, 2] = c_new

        config.IS_MAPPING = self.IS_MAPPING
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

        config.MAP_MATRIX = cv2.getPerspectiveTransform(points_in,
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

        config.WARP_MATRIX = np.dot(T, warp_perspective_matrix)

        config.W_WARPED = int(w_road * 3)
        config.H_WARPED = int(h_road * 8)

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


class Multiple_Video_Streamer:
    def __init__(self, config):

        self.video_i = 0
        self.current_single_streamer = None
        self.video_writer = None

        self.streamers = []
        self.set_streamers(config=config)

        self.next_video(config=config)

    def next_video(self, config):
        self.current_single_streamer = self.streamers[self.video_i]
        self.current_single_streamer.set_params(config=config)
        self.video_i += 1
        print(
            f"Starting new video: {self.current_single_streamer.filename}. Frame count is {self.current_single_streamer.num_frames}")

        if config.SAVE_TRACKING_VIDEO:
            if self.current_single_streamer.video_writer is not None:
                self.current_single_streamer.video_writer.release()
            vw = cv2.VideoWriter(config.LOG_PATH + 'out_' + self.current_single_streamer.filename + '.avi',
                                 cv2.VideoWriter_fourcc(*'XVID'),
                                 float(config.TRACKING_FPS),  # FPS
                                 (config.W_SHOW, config.H_SHOW))  # Size
            self.current_single_streamer.video_writer = vw

        return 0

    def get_frame(self, config):
        return self.current_single_streamer.get_frame(config=config)

    def reset(self):
        self.video_i = 0

    def is_last_video(self, config):
        print(self.video_i, config.FILENAMES)
        return self.video_i == len(config.FILENAMES)

    def set_streamers(self, config):

        video_config = json.load(open(config.VIDEO_CONFIG_PATH, 'r'))

        for video in video_config['videos']:
            single_streamer = Single_Video_Streamer(file_path=video['path'],
                                                    config=config)
            for lane in video['lanes']:
                single_streamer.LANES += [Lane(name=lane['label'],
                                               line_points=lane['line_points'],
                                               type_counts=len(config.LABELS) * [0])]

            single_streamer.COUNTING_LINES_DICT = video['counting_lines']
            single_streamer.FLOW_DIRECTION_POINTS = np.array([video['flow_direction']['from_point'],
                                                              video['flow_direction']['to_point']])

            if video['is_mapping']:
                single_streamer.IS_MAPPING = video['is_mapping']
                single_streamer.W_ROAD_METERS = video['rectangle_meters']['width']
                single_streamer.H_ROAD_METERS = video['rectangle_meters']['height']

                points = []
                points += [video['quadrangle']['top_left']]
                points += [video['quadrangle']['top_right']]
                points += [video['quadrangle']['bottom_right']]
                points += [video['quadrangle']['bottom_left']]

                single_streamer.POINTS_IN = np.float32(points)

            self.streamers += [single_streamer]


class Frame_Streamer:
    def __init__(self, prefix, i, postfix):
        self.prefix = prefix
        self.postfix = postfix
        self.i = i

    def get_frame(self):
        path = self.prefix+str(self.i)+self.postfix
        print(path)
        frame = cv2.imread(path)

        return frame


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
        video_path = '../data/video_input/e_c.MOV'
        save_path = '../data/log/extract_frames/'
        FPS_FACTOR = 3

    extract_frames(video_path, save_path, FPS_FACTOR)
