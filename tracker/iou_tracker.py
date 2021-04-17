'''
IOU based tracker that tracks vehicles,
'''

import copy
import numpy as np
import logging
from tracker.track import Track

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class IOU_Tracker:
    def __init__(self, sensor, config):
        self.tracks = []
        self.sensor = sensor
        self.config = config

    def track(self, bboxes, frame):
        '''Deepcopy to keep the original boxes intact for drawing'''
        bboxes = copy.deepcopy(bboxes)

        for track in self.tracks:

            bbox, _ = self.get_best_bbox(track, bboxes)

            '''
            If best bbox is found, update track.
            Else, handle the broken track
            '''

            if bbox is not None:
                track.update(bbox=bbox)
                bboxes.remove(bbox)
            else:
                self.handle_broken(track)

        self.create_tracks(bboxes, frame)

    def get_best_bbox(self, track, bboxes):
        bbox = None
        iou_max = self.config.IOU_TRACKING_THRESHOLD
        '''
        Find the best match bbox
        '''
        for bbox_check in bboxes:

            iou = IOU_Tracker.bbox_iou(track.predicted_bbox, bbox_check)

            if iou > iou_max:
                iou_max = iou
                bbox = bbox_check

        return bbox, iou_max

    def handle_broken(self, track):
        if track.miss_count > self.config.REMOVE_AFTER_FRAMES:
            self.tracks.remove(track)
        else:
            track.miss_count += 1
            # track.update_missed(self.config=self.config)

    def create_tracks(self, bboxes, frame):
        '''
        Create tracks for unassigned bboxes that have entered
        '''

        for i, bbox in enumerate(bboxes):
            logging.debug(f"Detected---------{i}------{self.config.LABELS[bbox.get_label()]}, " +
                          f"{bbox.c:.2f}, ymax = {bbox.ymax:.2f}, xmax = {bbox.xmax:.2f}")

            '''
            Box should have high confidence
            '''
            if bbox.c < self.config.START_TRACK_THRESHOLD:
                continue

            '''
            All four corners of bbox should be inside the tracking region
            '''
            if not np.all((bbox.two_corners > self.config.TRACKING_REIGION) == np.array([[True,True],[False,False]])):
                continue

            self.tracks += [Track(bbox=bbox,
                                  config=self.config)]

            logging.debug(f"{self.config.LABELS[bbox.get_label()]}, " +
                          f"{bbox.c:.2f} is seen, creating track")

    @staticmethod
    def _interval_overlap(interval_a, interval_b):
        x1, x2 = interval_a
        x3, x4 = interval_b

        if x3 < x1:
            if x4 < x1:
                return 0
            else:
                return min(x2, x4) - x1
        else:
            if x2 < x3:
                return 0
            else:
                return min(x2, x4) - x3

    @staticmethod
    def bbox_iou(box1, box2):

        intersect_w = IOU_Tracker._interval_overlap([box1.xmin, box1.xmax],
                                                    [box2.xmin, box2.xmax])
        intersect_h = IOU_Tracker._interval_overlap([box1.ymin, box1.ymax],
                                                    [box2.ymin, box2.ymax])

        intersect = intersect_w * intersect_h

        w1, h1 = box1.xmax-box1.xmin, box1.ymax-box1.ymin
        w2, h2 = box2.xmax-box2.xmin, box2.ymax-box2.ymin

        union = w1*h1 + w2*h2 - intersect

        return float(intersect) / union
