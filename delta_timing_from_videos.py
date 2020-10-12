#!/usr/bin/env python
'''
Given a set of streams with road configuration, get timings

* Any number of streams, any angle
* Each stream can have any number of lanes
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
from sensor.sensor import Sensor
from other.drawing import Drawing
from timer.delta_timer import Delta_Timer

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


class Counter(Sensor):
    def __init__(self,
                 streamer,
                 Tracker_Class,
                 config):

        super().__init__(streamer=streamer,
                         Tracker_Class=Tracker_Class,
                         config=config)

    def do_per_vehicle(self, track):
        '''
        Overidden from superclass
        '''

        track.frame_i = self.streamer.frame_i
        track.timestamp_s = self.streamer.frame_i / self.streamer.VIDEO_FPS

        lane = self.get_lane(track)
        lane.type_counts[track.label_i] += 1


def get_timing():
    global config

    streams_manager = Streams_Manager(config=config)

    sensors = [Counter(streamer=streamer,
                       Tracker_Class=IOU_Tracker,
                       config=config)
               for streamer in streams_manager.streamers]
    lanes = [lane
             for sensor in sensors
             for lane in sensor.LANES]
    for lane in lanes:
        lane.PCUs = config.PCUs

    timer = Delta_Timer(PARAM_DICT=streams_manager.PARAM_DICT,
                        LANES=lanes)

    '''
    Verify that all streams have equal fractional FPS
    '''
    assert np.allclose(streams_manager.streamers[0].TRACKING_FPS, [streamer.TRACKING_FPS
                                                                   for streamer in streams_manager.streamers])
    tracking_fps = streams_manager.streamers[0].TRACKING_FPS
    frames_per_cycle = int(tracking_fps * 5)  # timer.cycle_time
    frame = None

    cnn = CNN(config)

    '''
    Every cycle
    '''
    while True:
        timer.num_cycles += 1
        '''
        Every sampling
        '''
        for _ in range(frames_per_cycle):
            '''
            Every stream
            '''
            for i, sensor in enumerate(sensors):
                frame = sensor.streamer.get_frame()

                if frame is None:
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
                                     video_writer=sensor.streamer.video_writer,
                                     config=config,
                                     frame_name=f'Stream {i}')
            if frame is None:
                if config.SAVE_TRACKING_VIDEO:
                    for streamer in streams_manager.streamers:
                        streamer.video_writer.release()
                cv2.destroyAllWindows()
                return()

        timer.calculate_times()
        frames_per_cycle = int(tracking_fps * 5)  # timer.cycle_time
        timer.reset_counts()
        print('Dynamic phase timings: ',
              [p.green_dynamic for p in timer.PHASES])


if __name__ == "__main__":
    get_timing()
