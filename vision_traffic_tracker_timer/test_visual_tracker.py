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
from cnn.utils import BoundBox
import time


def draw_bbox(frame,
              bbox,
              color,
              text='',
              thickness=config.LINE_THICKNESS):

    xmin = int(bbox.xmin * 384)
    ymin = int(bbox.ymin * 384)
    xmax = int(bbox.xmax * 384)
    ymax = int(bbox.ymax * 384)

    cv2.rectangle(frame,
                  (xmin, ymin),
                  (xmax, ymax),
                  color,
                  thickness)

    cv2.putText(frame,
                text,
                (xmin, ymin - 13),
                cv2.FONT_HERSHEY_SIMPLEX,
                1e-3 * config.H_SHOW,
                color,
                thickness)


# video_path = 'data/other_videos/pasan/colombokottawa3.MTS'
video_path = 'D:/Vision Traffic/track_time_git/vision_traffic_tracker_timer/data/video_input/e_l.MOV'

cnn = CNN(WEIGHTS_PATH=config.WEIGHTS_PATH,
          LABELS=config.LABELS,
          IMAGE_H=384,
          IMAGE_W=384,
          OBJ_THRESHOLD=config.OBJ_THRESHOLD,
          NMS_THRESHOLD=config.NMS_THRESHOLD,
          ANCHORS=config.ANCHORS)

cap = cv2.VideoCapture(video_path)
i = 0
bboxes_cnn = []
visual_trackers = []

while(cap.isOpened()):
    ret, frame = cap.read()
    i += 1

    frame = cv2.resize(frame, (384, 384))
    bboxes_visual = []

    if i == 1 or i % 60 == 0:
        bboxes_cnn = cnn.predict(frame)
        visual_trackers = []
        bboxes_visual = []

        for bbox in bboxes_cnn:
            bbox_xywh = bbox.get_int_xywh(HEIGHT=384,
                                          WIDTH=384)
            # visual_tracker = cv2.TrackerCSRT_create()
            visual_tracker = cv2.TrackerMOSSE_create()
            ok = visual_tracker.init(frame, bbox_xywh)
            print('Visual init ok -> ', ok, bbox_xywh)
            visual_trackers += [visual_tracker]

    else:
        bboxes_visual = []
        for visual_tracker in visual_trackers:
            ok, bbox_xywh = visual_tracker.update(frame)

            bbox = BoundBox(0, 0, 0, 0)
            bbox.set_int_xywh(bbox_xywh, 384, 384)

            bboxes_visual += [bbox]

    print(len(bboxes_cnn))

    for bbox in bboxes_cnn:
        draw_bbox(frame, bbox, (0, 255, 0))

    for bbox in bboxes_visual:
        draw_bbox(frame, bbox, (255, 0, 255))

    cv2.imshow('frame', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

    # time.sleep(.100)

cap.release()
cv2.destroyAllWindows()
