'''
Track Class
'''

import copy
import numpy as np

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Track:
    def __init__(self, bbox, config):

        self.is_counted = False
        self.bbox = copy.deepcopy(bbox)
        self.archive = [bbox]
        self.config = config

        self.prev_bbox = self.bbox
        self.predicted_bbox = copy.deepcopy(bbox)
        # '''
        # Move first bbox in flow direction for prediction
        # '''
        # self.predicted_bbox.xmax += self.config.FLOW_DIRECTION[0] * bbox.width/2
        # self.predicted_bbox.xmin += self.config.FLOW_DIRECTION[0] * bbox.width/2
        # self.predicted_bbox.ymax += self.config.FLOW_DIRECTION[1] * bbox.height/2
        # self.predicted_bbox.ymin += self.config.FLOW_DIRECTION[1] * bbox.height/2

        self.miss_count = 0
        self.left_count = 0

        self.cum_confidences = bbox.c * bbox.classes  # Numpy array
        self.confidence = bbox.c * bbox.score
        self.label_i = bbox.label

        self.log_speed_dict = {}
        self.log_enter_list = []

        self.counted_info = {}

    def update(self, bbox):

        self.archive += [self.bbox]
        self.prev_bbox = self.bbox

        '''
        Update predicted bbox by first order
        '''
        self.predicted_bbox = copy.deepcopy(bbox)
        delta = bbox.center_point - self.prev_bbox.center_point
        self.predicted_bbox.xmin += delta[0]
        self.predicted_bbox.xmax += delta[0]
        self.predicted_bbox.ymin += delta[1]
        self.predicted_bbox.ymax += delta[1]

        self.bbox = copy.deepcopy(bbox)

        self.miss_count = 0

        '''
        The class confidences (scaled by object confidence) are accumulated
        along the track for better prediction.
        '''
        self.cum_confidences += bbox.c * bbox.classes  # Numpy array
        self.confidence = np.max(self.cum_confidences) / \
            np.sum(self.cum_confidences)
        self.label_i = np.argmax(self.cum_confidences)

    @property
    def line_segment(self):
        return np.array([self.prev_bbox.point,self.bbox.point])

    @property
    def label_text(self):
        return self.config.LABELS[self.label_i]
