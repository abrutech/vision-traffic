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

from cnn.yolov2 import CNN
from config import config
from video_streamers.video_streamers import File_Streamer, Files_Manager
from tracker.iou_tracker import IOU_Tracker
from sensor.vehicle_counter import Vehicle_Counter
from config import Lane

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)


def run_analytics(config):

    files_manager = Files_Manager(config=config)

    sensor = Vehicle_Counter(cnn=CNN(WEIGHTS_PATH=config.WEIGHTS_PATH,
                                     LABELS=config.LABELS,
                                     IMAGE_H=config.H_NN_INPUT,
                                     IMAGE_W=config.W_NN_INPUT,
                                     OBJ_THRESHOLD=config.OBJ_THRESHOLD,
                                     NMS_THRESHOLD=config.NMS_THRESHOLD,
                                     ANCHORS=config.ANCHORS),
                             tracker=IOU_Tracker(),
                             streams_manager=files_manager,
                             config=config)

    if config.SAVE_TRACKING_FRAMES:
        save_count = 0

    start_time = time.time()
    while True:

        frame, is_detect = files_manager.get_frame(config=config)

        if frame is not None:  # Valid frame
            sensor.after_frame(frame=frame,
                               is_detect=is_detect,
                               save_count=save_count,
                               config=config)

        else:   # Video done
            if not files_manager.is_last_video(config):  # This video done

                sensor.after_video()
                print('Video: ', config.STREAM_NAME)
                files_manager.next_video(config=config)
                continue

            else:  # All videos done
                sensor.after_cycle(config)

                print("All Videos Done")
                files_manager.reset()
                cv2.destroyAllWindows()
                break
    end_time = time.time()

    print("Time taken: ", end_time-start_time)


if __name__ == "__main__":
    run_analytics(config=config)
