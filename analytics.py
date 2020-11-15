#!/usr/bin/env python
'''
Given a directory of videos, print analytics in terminal
'''

import os
import sys
import logging
import cv2
import numpy as np
import time
import argparse
import copy

from cnn.yolov2 import CNN
from config import Config
from streamer.streamers import File_Streamer, Streams_Manager
from tracker.iou_tracker import IOU_Tracker
from sensor.sensor import Analyzer
from other.drawing import Drawing

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2020"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Development"

config = Config()

'''
Configure Logging from Command Line Argument
'''
time_str = time.strftime('%Y-%m-%d--%H-%M', time.localtime(time.time()))
parser = argparse.ArgumentParser()
parser.add_argument("-log",
                    "--log",
                    default="INFO",
                    help=("Provide logging level. "
                          "Example --log WARNING', default='INFO'"))
log_level_str = parser.parse_args().log
log_level_num = getattr(logging, log_level_str.upper())
log_dir = f"{config.LOG_PATH}logs"
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
logging.basicConfig(filename=f"{log_dir}/{time_str}_{log_level_str}.log",
                    level=log_level_num)
logging.getLogger().addHandler(logging.StreamHandler())

# Suppress Tensorflow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)


def run_analytics():
    global config

    streams_manager = Streams_Manager(config=config)
    cnn = CNN(config)

    start_time = time.time()

    '''
    For every stream
    '''
    for streamer in streams_manager.streamers:
        logging.info(f"Starting new stream: {streamer.STREAM_NAME}")

        sensor = Analyzer(streamer=streamer,
                          Tracker_Class=IOU_Tracker,
                          config=config)

        '''
        For every frame
        '''
        while True:
            frame = streamer.get_frame()

            if frame is None:  # Done
                if config.SAVE_TRACKING_VIDEO:
                    streamer.video_writer.release()
                break

            debug_frame = copy.deepcopy(frame) if __debug__ else None

            bboxes = cnn.predict(image=frame)

            sensor.tracker.track(bboxes=bboxes,
                                 frame=frame)

            sensor.measure()

            Drawing.visual_debug(frame=debug_frame,
                                 bboxes=bboxes,
                                 tracks=sensor.tracker.tracks,
                                 tracks_leaving=sensor.tracker.tracks_leaving,
                                 sensor=sensor,
                                 video_writer=streamer.video_writer,
                                 config=config)
    cv2.destroyAllWindows()
    end_time = time.time()
    print("Time taken: ", end_time-start_time)


if __name__ == "__main__":
    run_analytics()
