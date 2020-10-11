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
from video_files_managers.video_files_managers import Single_Video_files_manager, Files_Manager, Frame_files_manager
from tracker.iou_tracker import IOU_Tracker
from timer.delta_timer import Timer
from sensor.weighted_flow_sensor import Weighted_Flow_Sensor

if config.MQTT_PUBLISH:
    from communication.mqtt_thingspeak import MQTT_Client

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)


def timing_from_phase_videos(config):

    if config.MQTT_PUBLISH:
        mqtt_client = MQTT_Client()

    files_manager = Multiple_Video_files_manager(config=config)

    sensor = Weighted_Flow_Sensor(cnn=CNN(WEIGHTS_PATH=config.WEIGHTS_PATH,
                                          LABELS=config.LABELS,
                                          IMAGE_H=config.H_NN_INPUT,
                                          IMAGE_W=config.W_NN_INPUT,
                                          OBJ_THRESHOLD=config.OBJ_THRESHOLD,
                                          NMS_THRESHOLD=config.NMS_THRESHOLD,
                                          ANCHORS=config.ANCHORS),

                                  tracker=IOU_Tracker(),
                                  config=config)
    timer = Timer(config=config)

    if config.SAVE_TRACKING_FRAMES:
        save_count = 0

    while True:
        frame, is_detect = files_manager.get_frame(config=config)
        way_n = files_manager.current_single_files_manager.way_n

        if frame is not None:  # Valid frame
            frame = sensor.after_frame(frame=frame,
                                       is_detect=is_detect,
                                       num_frames=files_manager.current_single_files_manager.num_frames,
                                       way_n=way_n,
                                       config=config)

            if config.SAVE_TRACKING_FRAMES:
                cv2.imwrite(config.LOG_PATH + 'debug_frames/' + files_manager.current_single_files_manager.filename +
                            str(save_count)+'.jpg', frame)
                save_count += 1
            if config.SAVE_TRACKING_VIDEO:
                files_manager.current_single_files_manager.video_writer.write(
                    frame)
            if config.SHOW_TRACKING:
                cv2.imshow('Tracking', frame)
                cv2.waitKey(25)

        else:   # Video done
            if not files_manager.is_last_video(config):  # This video done

                sensor.after_video()

                print('Video: ', files_manager.current_single_files_manager.filename)
                for lane_n, lane in config.LANES[way_n].items():
                    print(lane_n, lane.cycle_measure)

                files_manager.next_video(config=config)
                continue

            else:  # All videos done
                sensor.after_cycle(config)
                timer.calculate_times(config=config)

                # m = sense_control.way_measures
                # data_list = [m['n'], m['e'], m['s'], m['w'], sum(m.values())]
                # mqtt_client.publish(data_list)
                if config.MQTT_PUBLISH:
                    data = [phase.cycle_critical_pcu for phase in config.PHASES]
                    data += [sum(data)]
                    print("DATA--------------------------->", data)
                    mqtt_client.publish(data)

                print('timings: ', [
                      phase.green_dynamic for phase in config.PHASES])

                print("All Videos Done")
                files_manager.reset()
                cv2.destroyAllWindows()
                break


if __name__ == '__main__':
    timing_from_phase_videos(config=config)
