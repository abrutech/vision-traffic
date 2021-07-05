#!/usr/bin/env python
'''
Classes that support video streaming from files and streams.
'''

import os
import cv2
import sys
import logging
from algorithm.profiling import profile

from cnn.yolov5 import CNN

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

def stream_predict(stream_info_d, config, in_bboxes):
    cnn = CNN(config)

    for s, info in stream_info_d.items():
        logging.info(f"Starting new stream: {s}")

        frame_i = 0
        video = cv2.VideoCapture(info['PATH'])
        while True:
            '''
            Reduce frame rate (skip frames) to TRACKING_FPS_FACTOR
            '''
            while True:
                frame_i += 1
                _, frame = video.read()

                '''end'''
                if frame is None:  # Done
                    video.release()
                    in_bboxes.send(None)
                    return None

                '''Nth frame'''
                is_track = (frame_i > config.START_FRAME_I) and (frame_i % info['TRACKING_FPS_FACTOR_INT'] == 0)
                if is_track:
                    break

            bboxes = cnn.predict_bboxes(frame)
            in_bboxes.send((s, frame_i, bboxes, frame))

def get_stream_info(path, TRACKING_FPS_APPROX):
    video = cv2.VideoCapture(path)

    if video is None:
        return None

    if not video.isOpened():
        return None

    '''
    Fractional Tracking FPS

    * Say, video.fps = 10 and TRACKING_FPS_APPROX = 3
    * self.TRACKING_FPS_FACTOR = int(10/3) = int(3.3) = 3
    * We choose one every three frames out of 10 frames a second
    * Hence, resulting actual FPS is 3.3 (= fps/int_factor), not 3
    * 3.3 should be used to measure velocity and all
    '''
    
    VIDEO_FPS = video.get(cv2.CAP_PROP_FPS)
    TRACKING_FPS_FACTOR_INT =  round(VIDEO_FPS/TRACKING_FPS_APPROX)
    TRACKING_FPS = VIDEO_FPS / TRACKING_FPS_FACTOR_INT

    info = {
        'FILENAME': os.path.splitext(os.path.basename(path))[0],
        'PATH': path,
        'WIDTH': video.get(cv2.CAP_PROP_FRAME_WIDTH),
        'HEIGHT': video.get(cv2.CAP_PROP_FRAME_HEIGHT),
        'VIDEO_FPS': VIDEO_FPS,
        'TRACKING_FPS_FACTOR_INT': TRACKING_FPS_FACTOR_INT,
        'TRACKING_FPS': TRACKING_FPS,
        'COUNTER_FRAMES': TRACKING_FPS//4
    }
    video.release()

    return info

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
