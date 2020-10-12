import cv2
import numpy as np

if True:
    import os
    import sys
    os.chdir('..')
    sys.path.append("./")

from cnn.yolov2 import CNN
from config import Config
from cnn.utils import BoundBox
import time

config = Config()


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
cnn = CNN(config)
cap = cv2.VideoCapture('data/video_input/angle6.m4v')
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

            '''
            Visual Tracker choices:
            # Mosse: init:   3.7 ms, update: 545 us - Less accurate
            # KCF  : init:  1.55 ms, update: 536 us - Somewhat accurate
            # CSRT : init:  46.9 ms, update: 550 us - Most accurate
            '''

            visual_tracker = cv2.TrackerCSRT_create()
            # visual_tracker = cv2.TrackerKCF_create()
            # visual_tracker = cv2.TrackerMOSSE_create()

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

    time.sleep(.100)

cap.release()
cv2.destroyAllWindows()
