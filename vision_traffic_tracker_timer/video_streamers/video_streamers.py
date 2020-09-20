#!/usr/bin/env python
'''
Read a set of / single video and supply frame by frame.
'''

import os
import cv2
import sys
import numpy as np
from config import Lane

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
        self.LANES = []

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

    def set_mapping(self, config):
        if config.IS_MAPPING:
            '''
            Calculate Perspective Matrix for Distance Mapping
            '''
            points_in = config.POINTS_IN  # [0,1]
            points_meters = np.float32([
                [0, 0],
                [config.W_ROAD_METERS, 0],
                [config.W_ROAD_METERS, config.H_ROAD_METERS],
                [0, config.H_ROAD_METERS]])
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
            w_road = config.W_ROAD_METERS * config.PIXELS_PER_METER
            h_road = config.H_ROAD_METERS * config.PIXELS_PER_METER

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
        self.video_i += 1
        print(
            f"Starting new video: {self.current_single_streamer.filename}. Frame count is {self.current_single_streamer.num_frames}")

        if config.SAVE_TRACKING_VIDEO:
            if self.current_single_streamer.video_writer is not None:
                self.current_single_streamer.video_writer.release()
            self.current_single_streamer.video_writer = cv2.VideoWriter(config.LOG_PATH + 'out_' + self.current_single_streamer.filename + '.avi',
                                                                        cv2.VideoWriter_fourcc(
                                                                            *'XVID'),
                                                                        # FPS
                                                                        float(
                                                                            config.TRACKING_FPS),
                                                                        # Size
                                                                        (config.W_SHOW,
                                                                         config.H_SHOW)
                                                                        )

        return 0

    def get_frame(self, config):
        return self.current_single_streamer.get_frame(config=config)

    def reset(self):
        self.video_i = 0

    def is_last_video(self, config):
        print(self.video_i, config.FILENAMES)
        return self.video_i == len(config.FILENAMES)

    def set_streamers(self, config):

        def get_limits(string, W, H):
            full_lims = string.split('-')
            return float(full_lims[0])/W, float(full_lims[1])/W

        with open(config.VIDEO_CONFIG_FILE, 'r') as f:
            while True:
                line = f.readline()
                if not line:
                    break

                line = line.replace(' ', '').replace('\n', '')
                if len(line) == 0 or line[0] == '#':
                    continue

                params = line.split(',')

                file_path = params.pop(0)
                single_streamer = Single_Video_Streamer(file_path=file_path,
                                                        config=config)
                W = single_streamer.WIDTH
                H = single_streamer.HEIGHT

                config.IS_MAPPING = True
                config.POINTS_IN = np.float32([[510, 562],
                                               [1100, 555],
                                               [1297, 935],
                                               [65, 955]]) / np.float32([single_streamer.WIDTH,
                                                                         single_streamer.HEIGHT])

                config.W_ROAD_METERS = 11.6
                config.H_ROAD_METERS = 25

                single_streamer.set_mapping(config)

                print(params)
                LANES = []
                for param in params:
                    name, str_limits = param.split(':')
                    limits = get_limits(string=str_limits, W=W, H=H)
                    lane = Lane(name=name, x_limits=limits,
                                type_counts=len(config.LABELS) * [0])
                    LANES += [lane]

                single_streamer.LANES = LANES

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
