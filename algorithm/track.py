'''
Track Class
'''

from cnn.bbox_utils import BoundBox
import copy
import numpy as np
import math

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Track:
    def __init__(self, bbox, config):

        self.archive = [bbox.point, bbox.point]
        self.config = config

        self.bbox = copy.deepcopy(bbox)
        self.predicted_bbox = copy.deepcopy(bbox)
        self.prev_bbox_point = self.bbox.point

        self.miss_count = 0
        self.left_count = 0

        self.cum_confidences = bbox.conf_classes
        self.confidence = bbox.conf
        self.label_i = bbox.label_i

        self.log_speed_dict = {}
        self.log_enter_list = []
        self.log_exit_list  = []

        self.delta_x = 0
        self.delta_y = 0

        self.counted_info = {}

    def update(self, bbox):

        self.miss_count = 0

        '''
        The class confidences (scaled by object confidence) are accumulated
        along the track for better prediction.
        '''
        self.cum_confidences = self.cum_confidences*0.7 + bbox.conf_classes*0.3  # Numpy array
        self.confidence = np.max(self.cum_confidences) / np.sum(self.cum_confidences)
        self.label_i = np.argmax(self.cum_confidences)

        '''
        Update mean delta, check if moving
        '''

        self.delta_x = self._smooth(old=self.delta_x, new=bbox.point[0] - self.prev_bbox_point[0])
        self.delta_y = self._smooth(old=self.delta_y, new=bbox.point[1] - self.prev_bbox_point[1])

        norm_delta = (self.delta_x**2 + self.delta_y**2)**0.5
        max_size = np.max(self.bbox.wh)
        is_moving = norm_delta > max_size * self.config.MOVE_RATIO_THRESHOLD

        if is_moving:
            '''
            Update predicted bbox by first order
            '''
            self.predicted_bbox = copy.deepcopy(bbox)
            self.predicted_bbox.two_points += bbox.two_points - self.bbox.two_points
            self.bbox = copy.deepcopy(bbox)

            self.prev_bbox_point = bbox.point

            '''
            Update representative point: Point where bbox edges intersect the ray denoted by mean delta
            '''

            delta_unit_x = self.delta_x/norm_delta
            delta_unit_y = self.delta_y/norm_delta

            edge_x = bbox.two_points[1,0] if delta_unit_x > 0 else bbox.two_points[0,0]
            edge_y = bbox.two_points[1,1] if delta_unit_y > 0 else bbox.two_points[0,1]

            x_dist = math.inf if delta_unit_x == 0 else (edge_x - bbox.point[0])/delta_unit_x
            y_dist = math.inf if delta_unit_y == 0 else (edge_y - bbox.point[1])/delta_unit_y

            if abs(x_dist) < abs(y_dist):
                self.point = (edge_x, x_dist * delta_unit_y + bbox.point[1])
            else:
                self.point = (y_dist * delta_unit_x + bbox.point[0], edge_y)

            self.archive += [self.point]

    @property
    def line_segment(self):
        return np.array([self.archive[-2],self.archive[-1]])

    @property
    def label_text(self):
        return self.config.LABELS[self.label_i]

    def _smooth(self, old, new):
        return old*(1-self.config.TRACK_ALPHA) + new*self.config.TRACK_ALPHA
