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

from cnn.yolov2 import CNN
from config import config
from streamer.streamers import File_Streamer, Streams_Manager
from tracker.iou_tracker import IOU_Tracker
from sensor.vehicle_counter import Vehicle_Counter

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2020"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Development"


'''
Configure Logging from Command Line Argument
'''
time_str = time.strftime('%Y-%m-%d--%H-%M', time.localtime(time.time()))
parser = argparse.ArgumentParser()
parser.add_argument("-log",
                    "--log",
                    default="WARNING",
                    help=("Provide logging level. "
                          "Example --log debug', default='warning'"))
log_level_str = parser.parse_args().log
log_level_num = getattr(logging, log_level_str.upper())
logging.basicConfig(filename=f"{config.LOG_PATH}logs/{time_str}_{log_level_str}.log",
                    level=log_level_num)
logging.getLogger().addHandler(logging.StreamHandler())

# Suppress Tensorflow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)


def run_analytics(config):

    streams_manager = Streams_Manager(config=config)

    sensor = Vehicle_Counter(cnn=CNN(WEIGHTS_PATH=config.WEIGHTS_PATH,
                                     LABELS=config.LABELS,
                                     IMAGE_H=config.H_NN_INPUT,
                                     IMAGE_W=config.W_NN_INPUT,
                                     OBJ_THRESHOLD=config.OBJ_THRESHOLD,
                                     NMS_THRESHOLD=config.NMS_THRESHOLD,
                                     ANCHORS=config.ANCHORS),
                             tracker=IOU_Tracker(),
                             streams_manager=streams_manager,
                             config=config)

    if config.SAVE_TRACKING_FRAMES:
        save_count = 0

    start_time = time.time()
    while True:

        frame, is_detect = streams_manager.get_frame(config=config)

        if frame is not None:  # Valid frame
            sensor.after_frame(frame=frame,
                               is_detect=is_detect,
                               save_count=save_count,
                               config=config)

        else:   # Video done
            if not streams_manager.is_last(config):  # This video done

                sensor.after_video()
                print('Video: ', config.STREAM_NAME)
                streams_manager.next_stream(config=config)
                continue

            else:  # All videos done
                sensor.after_cycle(config)

                print("All Videos Done")
                streams_manager.reset()
                cv2.destroyAllWindows()
                break
    end_time = time.time()

    print("Time taken: ", end_time-start_time)


if __name__ == "__main__":
    run_analytics(config=config)
