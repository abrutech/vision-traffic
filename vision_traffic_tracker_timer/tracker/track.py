'''
Track Class
'''

import copy
import cv2
import numpy as np

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Track:
    def __init__(self, frame, bbox, config):
        # '''
        # Initiate visual tracker
        # '''
        # bbox_xywh = bbox.get_int_xywh(HEIGHT=config.H_NN_INPUT,
        #                               WIDTH=config.W_NN_INPUT)
        # self.visual_tracker = config.TRACKER_CREATE()
        # self.visual_tracker.init(frame, bbox_xywh)

        self.bbox = copy.deepcopy(bbox)
        # self.bbox_cnn = self.bbox
        self.bbox_visual = None
        self.archive = [bbox]  # To draw the track only

        '''
        Move first bbox in flow direction for prediction
        '''
        self.predicted_bbox = copy.deepcopy(bbox)
        self.predicted_bbox.xmax += config.FLOW_DIRECTION[0] * bbox.width/2
        self.predicted_bbox.xmin += config.FLOW_DIRECTION[0] * bbox.width/2
        self.predicted_bbox.ymax += config.FLOW_DIRECTION[1] * bbox.height/2
        self.predicted_bbox.ymin += config.FLOW_DIRECTION[1] * bbox.height/2

        self.miss_count = 0
        self.left_count = 0

        self.cum_confidences = bbox.c * bbox.classes  # Numpy array
        self.confidence = bbox.c * bbox.score
        self.label_i = bbox.label

        self.deltas_meters = [[None, None]]*config.NUM_LAST_VELOCITY_FRAMES
        self.point_old_warped = cv2.perspectiveTransform(np.float32([[bbox.proj_point[0:2]]]),
                                                         config.MAP_MATRIX)[0]

        self.leaving_lane_i = None
        self.velocity_kmph = 0
        self.time_headway_s = 0
        self.space_headway_m = 0
        self.prev_vehicle_label_text = ''

    # def visual_update(self, frame, config):
    #     bbox_found, bbox_xywh = self.visual_tracker.update(frame)

    #     bbox = copy.deepcopy(self.bbox)
    #     bbox.set_int_xywh(xywh=bbox_xywh,
    #                       HEIGHT=config.H_NN_INPUT,
    #                       WIDTH=config.W_NN_INPUT)
    #     self.set_info(bbox=bbox, is_detect=False, config=config)

    #     return bbox_found

    def detection_update(self, bbox, frame, iou, config):
        # '''
        # Re-Initiate visual tracker if box has strayed too much
        # '''
        # if iou < config.DETECTION_INITIALIZE_THRESHOLD:
        # bbox_xywh = bbox.get_int_xywh(HEIGHT=config.H_NN_INPUT,
        #                               WIDTH=config.W_NN_INPUT)
        # self.visual_tracker.init(frame, bbox_xywh)

        self.set_info(bbox=bbox, is_detect=True, config=config)

    def set_info(self, bbox, is_detect, config):

        self.archive += [self.bbox]  # To draw the track only
        prev_bbox = self.bbox

        '''
        Update predicted bbox by first order
        '''
        self.predicted_bbox = copy.deepcopy(bbox)
        delta = bbox.center_point - prev_bbox.center_point
        self.predicted_bbox.xmin += delta[0]
        self.predicted_bbox.xmax += delta[0]
        self.predicted_bbox.ymin += delta[1]
        self.predicted_bbox.ymax += delta[1]

        self.bbox = copy.deepcopy(bbox)

        point_new_warped = cv2.perspectiveTransform(np.float32([[bbox.proj_point[0:2]]]),
                                                    config.MAP_MATRIX)[0]

        delta_warped = (point_new_warped-self.point_old_warped) / \
            (self.miss_count+1)
        delta_meters = delta_warped/config.PIXELS_PER_METER

        self.deltas_meters.pop(0)
        self.deltas_meters += [delta_meters]

        self.point_old_warped = point_new_warped

        # if is_detect:
        #     self.bbox_cnn = self.bbox
        # else:
        #     self.bbox_visual = self.bbox

        self.miss_count = 0
        self.LABELS = config.LABELS

        '''
        The class confidences (scaled by object confidence) are accumulated
        along the track for better prediction.
        '''
        # if is_detect:
        self.cum_confidences += bbox.c * bbox.classes  # Numpy array
        self.confidence = np.max(self.cum_confidences) / \
            np.sum(self.cum_confidences)
        self.label_i = np.argmax(self.cum_confidences)

    @property
    def label_text(self):
        return self.LABELS[self.label_i]
