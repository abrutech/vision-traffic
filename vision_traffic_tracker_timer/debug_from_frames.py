#!/usr/bin/env python
'''
Given a set of videos (path and filenames specified in config), prints timing
'''

import os
import logging
import cv2
import numpy as np

from cnn.yolov2 import CNN
from config import config
from video_streamers.video_streamers import Single_Video_Streamer, Multiple_Video_Streamer, Frame_Streamer
from tracker.iou_tracker import IOU_Tracker
from timer.delta_timer import Timer
from sensor.weighted_flow_sensor import Weighted_Flow_Sensor

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)

def debug_from_frames(config):
    streamer = Frame_Streamer(prefix = config.FRAME_STREAM_PREFIX, 
                              i = config.FRAME_STREAM_i, 
                              postfix = config.FRAME_STREAM_POSTFIX)

    sensor = Weighted_Flow_Sensor(cnn=CNN(WEIGHTS_PATH=config.WEIGHTS_PATH,
                                          LABELS=config.LABELS,
                                          IMAGE_H=config.H_NN_INPUT,
                                          IMAGE_W=config.W_NN_INPUT,
                                          OBJ_THRESHOLD=config.OBJ_THRESHOLD,
                                          NMS_THRESHOLD=config.NMS_THRESHOLD,
                                          ANCHORS=config.ANCHORS),
                                  tracker=IOU_Tracker(),
                                  config=config)

    while True:
        frame = streamer.get_frame()
        frame = sensor.after_frame(frame=frame,
                                       num_frames=100,
                                       way_n='n',
                                       config=config)

        if config.SAVE_TRACKING_FRAMES:
            cv2.imwrite(config.LOG_PATH + 'debug_frames/debug/' + str(streamer.i) + '.jpg', frame)

        cv2.imshow('Tracking', frame)
        cv2.waitKey(25)
        streamer.i += 1
    
if __name__ == '__main__':
    debug_from_frames(config=config)