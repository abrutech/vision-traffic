#!/usr/bin/env python
'''
Given a directory of videos, print analytics in terminal
'''

import os
import logging
import cv2
import time
import argparse
import copy
import json

from cnn.yolov5 import CNN
from config import Config
from streamer.streamers import File_Streamer
from other.drawing import Drawing
from profiling.profiling import profile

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
parser.add_argument("-l", "--log", default="INFO",
                    help=("Provide logging level. Example --log WARNING', default='INFO'"))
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

@profile
def run_analytics(streams_dicts):
    global config

    cnn = CNN(config)

    config.STREAMS_DICTS = streams_dicts
    streamers = [File_Streamer(STREAM_CONFIG_DICT=d,config=config) for d in streams_dicts]

    '''
    For every stream
    '''
    for streamer in streamers:
        logging.info(f"Starting new stream: {streamer.STREAM_NAME}")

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

            bboxes = cnn.predict_bboxes(frame)

            streamer.sensor.tracker.track(bboxes=bboxes,
                                          frame=frame)

            streamer.sensor.measure()

            if __debug__:
                for vehicle in streamer.sensor.counted_infos:
                    logging.info(vehicle)

                Drawing.visual_debug(frame=debug_frame,
                                    bboxes=bboxes,
                                    streamer=streamer,
                                    config=config)
                streamer.save_count += 1

            streamer.sensor.counted_infos = []

    if config.SHOW_TRACKING:
        cv2.destroyAllWindows()

if __name__ == "__main__":
    if args.is_server:
        print("Started in server mode")
    else:
        print("Started in local mode")


    if args.is_server:
        while streams_config_dict is not None:
            pass
    else:
        streams_config_dict = json.load(open('data/side.json','r'))

    run_analytics(streams_config_dict)
    # run_analytics.unwrapped() # disable profile
