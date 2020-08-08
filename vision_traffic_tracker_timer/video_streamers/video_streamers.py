#!/usr/bin/env python
'''
Read a set of / single video and supply frame by frame.
'''

import os
import cv2
import sys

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

        self.filename = os.path.basename(self.FILE_PATH)
        self.video = cv2.VideoCapture(self.FILE_PATH)
        self.num_frames = self.video.get(cv2.CAP_PROP_FRAME_COUNT)
        self.frame_i = -1
        self.VIDEO_FPS = self.video.get(cv2.CAP_PROP_FPS)
        self.FPS_FACTOR = int(self.VIDEO_FPS/config.PROCESSING_FPS)
        self.video_writer = None

        self.way_n = None
        for way_n in ('n', 'e', 'w', 's'):
            if way_n in self.filename:
                self.way_n = way_n

    def get_frame(self, config):
        while True:
            self.frame_i += 1
            _, frame = self.video.read()
            if self.frame_i % self.FPS_FACTOR == 0:
                break

        return frame


class Multiple_Video_Streamer:
    def __init__(self, config):

        self.video_i = 0
        self.current_single_streamer = None
        self.video_writer = None

        self.next_video(config=config)

    def next_video(self, config):
        self.filename = config.FILENAMES[self.video_i]
        file_path = config.DIRECTORY_PATH + self.filename

        self.current_single_streamer = Single_Video_Streamer(file_path=file_path,
                                                             config=config)
        self.video_i += 1
        print(
            f"Starting new video: {file_path}. Frame count is {self.current_single_streamer.num_frames}")

        if config.SAVE_TRACKING_VIDEO:
            if self.current_single_streamer.video_writer is not None:
                self.current_single_streamer.video_writer.release()
            self.current_single_streamer.video_writer = cv2.VideoWriter(config.LOG_PATH + 'out_' + self.filename + '.avi',
                                                                        cv2.VideoWriter_fourcc(
                                                                            *'XVID'),
                                                                        # FPS
                                                                        float(config.PROCESSING_FPS),
                                                                        # Size
                                                                        (config.W_SHOW, config.H_SHOW)
                                                                        )

        return 0

    def get_frame(self, config):
        return self.current_single_streamer.get_frame(config=config)

    def reset(self):
        self.video_i = 0

    def is_last_video(self, config):
        print(self.video_i, config.FILENAMES)
        return self.video_i == len(config.FILENAMES)

class Frame_Streamer():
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
