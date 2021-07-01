#!/usr/bin/env python
'''
Classes that support video streaming from files and streams.
'''

import os
import cv2
import sys

from cnn.yolov5 import CNN

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Streamer:
    '''
    Base class that defines a streamer (video file / stream).
    get_frame() is to be overidden in a subclass
    '''

    def __init__(self, label, path, config):

        self.label = label
        self.video = cv2.VideoCapture(path)
        self.config = config

        if not self.video.isOpened():
            error_text = f"Stream {path} cannot be opened"
            raise Exception(error_text)

        self.FILENAME = os.path.splitext(os.path.basename(path))[0]
        self.WIDTH = self.video.get(cv2.CAP_PROP_FRAME_WIDTH)
        self.HEIGHT = self.video.get(cv2.CAP_PROP_FRAME_HEIGHT)
        self.VIDEO_FPS = self.video.get(cv2.CAP_PROP_FPS)
        self.config = config

        '''
        Fractional Tracking FPS

        * Say, video.fps = 10 and TRACKING_FPS_APPROX = 3
        * self.TRACKING_FPS_FACTOR = int(10/3) = int(3.3) = 3
        * We choose one every three frames out of 10 frames a second
        * Hence, resulting actual FPS is 3.3 (= fps/int_factor), not 3
        * 3.3 should be used to measure velocity and all

        '''
        self.TRACKING_FPS_FACTOR_INT = round(self.VIDEO_FPS /
                                           self.config.TRACKING_FPS_APPROX)
        self.TRACKING_FPS = self.VIDEO_FPS / self.TRACKING_FPS_FACTOR_INT

        self.frame_i = -1

        self.COUNTER_FRAMES = self.TRACKING_FPS//4

    def get_frame(self):
        '''
        Reduce frame rate (skip frames) to TRACKING_FPS_FACTOR
        '''
        while True:
            self.frame_i += 1
            _, frame = self.video.read()

            if frame is None:  # Done
                self.video.release()
                return None, None, None

            is_track = (self.frame_i > self.config.START_FRAME_I) and (self.frame_i % self.TRACKING_FPS_FACTOR_INT == 0)

            if is_track:
                break

        cnn_frame = cv2.resize(frame,(self.config.CNN_W_IN,self.config.CNN_H_IN))
        cnn_frame = cv2.cvtColor(cnn_frame,cv2.COLOR_BGR2RGB)
        
        return self.frame_i, CNN.prep_tensor(cnn_frame), frame


def extract_frames_from_video(video_path, save_path, FPS_FACTOR):

    for path in [video_path, save_path]:
        print(path, ' does not exist')
        return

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

    extract_frames_from_video(video_path, save_path, FPS_FACTOR)
