#!/usr/bin/env python
'''
Given a directory of videos, save analytics to CSV file
'''

import os
import sys
from glob import glob
from pprint import pprint
import logging
import cv2
import numpy as np
import copy
import csv
import datetime

from cnn.yolov2 import CNN
from config import config
from video_streamers.video_streamers import Single_Video_Streamer, Multiple_Video_Streamer, Frame_Streamer
from tracker.iou_tracker import IOU_Tracker
from timer.delta_timer import Timer
from sensor.weighted_flow_sensor import Weighted_Flow_Sensor
from config import Lane
from time import time

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)


class Vehicle_Counter:
    def __init__(self,
                 cnn,
                 tracker,
                 streamer,
                 config
                 ):
        self.cnn = cnn
        self.tracker = tracker
        self.num_cycles = 0
        self.streamer = streamer
        self.prev_seconds = 0

    def after_frame(self, frame, is_detect, num_frames, lanes, csv_writer, config):
        '''
        Gamma correction
        '''
        if frame is None:
            return

        frame_gamma = copy.deepcopy(frame)
        frame_gamma = 255 * (frame_gamma/255)**(1/config.GAMMA)
        frame_gamma = frame_gamma.astype(np.uint8)
        frame_resized = cv2.resize(frame_gamma,
                                   (config.W_NN_INPUT, config.H_NN_INPUT))

        if is_detect:
            bboxes = self.cnn.predict(image=frame)
        else:
            bboxes = []

        self.tracker.track(bboxes=bboxes,
                           frame=frame_resized,
                           is_detect=is_detect,
                           config=config)

        if config.SHOW_TRACKING:
            frame = self.tracker.draw_tracking(frame, bboxes,
                                               LABELS=self.cnn.LABELS,
                                               lanes=lanes,
                                               config=config)  # self.cnn.LABELS
        self.update_lane_measures(lanes=lanes,
                                  csv_writer=csv_writer,
                                  config=config)

        return frame

    def update_lane_measures(self, lanes, csv_writer, config):
        for track in self.tracker.tracks_leaving:

            '''
            Hold ghost tracks to prevent double counting
            '''

            if track.left_count > config.GHOST_BOX_DURATIONS[track.label_i]:
                self.tracker.tracks_leaving.remove(track)
                continue

            elif track.left_count == 0:
                x_center = (track.bbox.xmax +
                            track.bbox.xmin)/2
                lane_name = ''

                for lane in lanes:
                    if lane.is_leaving_via(xmax=track.bbox.xmax, x_center=x_center, config=config):
                        lane_name = lane.name
                        lane.type_counts[track.label_i] += 1

                '''
                TIME HEADWAY

                * Time elapsed (seconds) between front bumper of previous vehicle
                    and front bumper of this vehicle crossing a line
                '''
                frame_i = self.streamer.current_single_streamer.frame_i
                seconds = frame_i / self.streamer.current_single_streamer.VIDEO_FPS
                time = str(datetime.timedelta(seconds=seconds))
                time_headway = seconds - self.prev_seconds
                self.prev_seconds = seconds

                track.time_headway_s = time_headway

                '''
                VELOCITY

                * After every tracking update, representative point of bbox is transformed
                    to warped space where pixels are propotional to meters
                * Warped_point (x,y) is subtrated from previous warped point to get delta_meters
                * Last N delta_meters are stored in a track
                * Median filter is applied to x, y coordinates seperately to find average
                * m/s is converted to kmph

                NOTE:
                * Experimented with applying median filter to r = sqrt(x**2 + y**2)
                * That gives slightly more error than applying median filter to (x,y) seperately

                '''

                deltas_meters = np.array([delta for delta in track.deltas_meters
                                          if delta[0] is not None])
                x_delta_meters = np.median(deltas_meters[0])
                y_delta_meters = np.median(deltas_meters[1])

                r_delta_meters = np.sqrt(x_delta_meters**2 + y_delta_meters**2)

                velocity_ms1 = r_delta_meters * config.TRACKING_FPS
                velocity_kmph = velocity_ms1 * 3.6

                track.velocity_kmph = int(velocity_kmph)

                '''
                SPACE HEADWAY
                '''

                '''
                DENSITY
                '''

                '''
                WRITE TO DATABASE
                '''

                label = config.LABELS[track.label_i]
                row = [time, frame_i, label, lane_name,
                       time_headway, velocity_kmph]

                csv_writer.writerow(row)

            track.left_count += 1

    def after_cycle(self, lanes, config):
        for lane in lanes:
            print(lane.name)
            print(lane.type_counts)

    def after_video(self):
        self.prev_seconds = 0
        self.tracker.reset()


def run_analytics(config):

    lane_config_path = 'data/video_input/videos.txt'
    csv_path = 'data/log/per_vehicle.csv'

    streamer = Multiple_Video_Streamer(config=config)

    sensor = Vehicle_Counter(cnn=CNN(WEIGHTS_PATH=config.WEIGHTS_PATH,
                                     LABELS=config.LABELS,
                                     IMAGE_H=config.H_NN_INPUT,
                                     IMAGE_W=config.W_NN_INPUT,
                                     OBJ_THRESHOLD=config.OBJ_THRESHOLD,
                                     NMS_THRESHOLD=config.NMS_THRESHOLD,
                                     ANCHORS=config.ANCHORS),
                             tracker=IOU_Tracker(),
                             streamer=streamer,
                             config=config)

    if config.SAVE_TRACKING_FRAMES:
        save_count = 0

    with open(csv_path, 'w', newline='') as csv_f:
        csv_writer = csv.writer(csv_f)
        csv_writer.writerow(['time', 'frame_i', 'type',
                             'lane', 'time_headway', 'velocity'])

        start_time = time()
        while True:
            if streamer.current_single_streamer.frame_i == 300:
                break

            frame, is_detect = streamer.get_frame(config=config)

            if frame is not None:  # Valid frame
                frame = sensor.after_frame(frame=frame,
                                           is_detect=is_detect,
                                           num_frames=streamer.current_single_streamer.num_frames,
                                           lanes=streamer.current_single_streamer.LANES,
                                           csv_writer=csv_writer,
                                           config=config)

                if config.SAVE_TRACKING_FRAMES:
                    if streamer.current_single_streamer.IS_MAPPING:
                        warped_frame = cv2.warpPerspective(frame,
                                                           config.WARP_MATRIX,
                                                           (config.W_WARPED, config.H_WARPED))
                        cv2.imwrite(config.LOG_PATH + 'warped_frames/' + streamer.current_single_streamer.filename +
                                    str(save_count) + '.jpg', warped_frame)

                        '''
                        Draw quadrangle on frame
                        '''
                        points = streamer.current_single_streamer.POINTS_IN * np.array([config.W_SHOW,
                                                                                        config.H_SHOW])
                        points = points.astype(np.int32).reshape((-1, 1, 2))

                        cv2.polylines(img=frame,
                                      pts=[points],
                                      isClosed=True,
                                      color=(153, 153, 255),
                                      thickness=2)
                    cv2.imwrite(config.LOG_PATH + 'debug_frames/' + streamer.current_single_streamer.filename +
                                str(save_count) + '.jpg', frame)

                    save_count += 1
                if config.SAVE_TRACKING_VIDEO:
                    streamer.current_single_streamer.video_writer.write(frame)
                if config.SHOW_TRACKING:
                    cv2.imshow('Tracking', frame)
                    cv2.waitKey(25)

            else:   # Video done
                if not streamer.is_last_video(config):  # This video done

                    sensor.after_video()
                    print('Video: ', streamer.current_single_streamer.filename)
                    streamer.next_video(config=config)
                    continue

                else:  # All videos done
                    sensor.after_cycle(streamer.current_single_streamer.LANES,
                                       config)

                    print("All Videos Done")
                    streamer.reset()
                    cv2.destroyAllWindows()
                    break
        end_time = time()

        print("Time taken: ", end_time-start_time)


if __name__ == "__main__":
    run_analytics(config=config)

# if __name__ == "__main__":
#     ms = Multiple_Video_Streamer(
#         lane_config_path='D:/Vision Traffic/track_time_git/vision_traffic_tracker_timer/data/video_input/videos.txt',
#         config=config)

#     for s in ms.streamers:
#         for lane in s.LANES:
#             print(s.filename, lane.name, lane.x_limits, lane.type_counts)
