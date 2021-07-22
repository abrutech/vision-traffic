'''
IOU based tracker that tracks vehicles,
'''

from cnn.bbox_utils import BoundBox
import copy
import numpy as np
import logging
from .track import Track

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class IOU_Tracker:
    def __init__(self, classes_i, config):
        self.tracks = []
        self.classes_i = classes_i
        self.TRACKING_REGION_NP = np.array(config.TRACKING_REGION)
        self.config = config

    def track(self, bboxes):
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

        self.create_tracks(bboxes)

    def get_best_bbox(self, track, bboxes):
        bbox = None
        iou_max = self.config.IOU_TRACKING_THRESHOLD
        '''
        Find the best match bbox
        '''
        for bbox_check in bboxes:

            iou = BoundBox.get_iou(track.predicted_bbox, bbox_check)

            if iou > iou_max:
                iou_max = iou
                bbox = bbox_check

        return bbox, iou_max

    def handle_broken(self, track):
        if track.miss_count > self.config.REMOVE_AFTER_FRAMES:
            self.tracks.remove(track)
        else:
            track.miss_count += 1

    def create_tracks(self, bboxes):
        '''
        Create tracks for unassigned bboxes that have entered
        '''

        for i, bbox in enumerate(bboxes):
            logging.debug(f"Detected---------{i}------{self.config.LABELS[bbox.label_i]}, " +
                          f"{bbox.conf:.2f}, ymax = {bbox.two_points[1,1]:.2f}, xmax = {bbox.two_points[1,0]:.2f}")
            
            '''
            Create tracks only for countable classes
            '''
            if bbox.label_i not in self.classes_i:
                continue

            '''
            Box should have high confidence
            '''
            if bbox.conf < self.config.START_TRACK_THRESHOLD:
                continue

            '''
            All four corners of bbox should be inside the tracking region
            '''
            if not np.all((bbox.two_points > self.TRACKING_REGION_NP) == np.array([[True,True],[False,False]])):
                continue

            self.tracks += [Track(bbox=bbox,
                                  config=self.config)]

            logging.debug(f"{self.config.LABELS[bbox.label_i]}, " +
                          f"{bbox.conf:.2f} is seen, creating track")


