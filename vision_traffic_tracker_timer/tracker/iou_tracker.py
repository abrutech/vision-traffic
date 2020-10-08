'''
IOU based tracker that tracks vehicles,
'''

import copy
import cv2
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
    def __init__(self):
        self.tracks = []
        self.tracks_leaving = []

    def track(self, bboxes, frame, is_detect, config):
        '''Deepcopy to keep the original boxes intact for drawing'''
        bboxes = copy.deepcopy(bboxes)

        for track in self.tracks:

            # bbox_found = track.visual_update(frame=frame, config=config)

            if is_detect:
                bbox, iou = self.get_best_bbox(track, bboxes, config)
                bbox_found = bbox is not None

                if bbox_found:
                    track.detection_update(bbox=bbox,
                                           frame=frame,
                                           iou=iou,
                                           config=config)
                    bboxes.remove(bbox)

            '''
            If best bbox is found, update track.
            Else, handle the broken track
            '''
            if bbox_found:
                if self.handle_double(track, config):
                    continue

                self.handle_leaving(track, config)

            else:
                if is_detect:
                    self.handle_broken(track, config)

            # '''Trim Track Archives to save memory'''
            # if len(track.archive) > 10:
            #     track.archive.pop(0)

        self.create_tracks(bboxes, frame, config)

    def get_best_bbox(self, track, bboxes, config):
        bbox = None
        iou_max = config.IOU_TRACKING_THRESHOLD
        '''
        Find the best match bbox
        '''
        for bbox_check in bboxes:

            iou = IOU_Tracker.bbox_iou(track.predicted_bbox, bbox_check)

            if iou > iou_max:
                iou_max = iou
                bbox = bbox_check

        return bbox, iou_max

    def handle_double(self, track, config):
        '''
        If given track overlaps with a track in left_tracks,
        then, it is a double track. Remove it
        '''
        is_double = False
        for left_track in self.tracks_leaving:
            if IOU_Tracker.bbox_iou(track.bbox, left_track.bbox) > config.DOUBLE_IOU_THRESHOLD:
                is_double = True

        if is_double:
            self.tracks.remove(track)

        return is_double

    def handle_leaving(self, track, config):
        '''
        Check if any corner of track is outside counting lines
        '''
        leaving_dot = np.einsum('lc,pc->lp',
                                config.PROJ_COUNTING_LINES,  # (lines,coords=3)
                                track.bbox.proj_corners)  # (4,3)
        is_outside = leaving_dot > 0  # (lines, points)
        is_outside = np.any(is_outside, axis=1)  # (lines)

        if not np.any(is_outside):
            return

        '''
        If yes, get Lane of vehicle
        '''
        lane_dot = np.einsum('aic,c->ai',
                             config.PROJ_LANE_LINES,  # (lanes, lines, coords)
                             track.bbox.proj_point)  # (coords)

        lane_result = lane_dot[..., 0] * lane_dot[..., 1] < 0  # (lanes)
        lane_i = np.argmax(lane_result)

        '''
        Check if this counting line considers this lane

        NOTE:
            - Some counting lines consider all lanes:
                lanes = config.COUNTING_LINE_LANES[counting_line_i] = []
                not lanes == True
            - Some lines consider only specific lanes
                config.COUNTING_LINE_LANES[counting_line_i] = [0,2]
        '''
        vehicle_leaving = False
        for check_line, lanes in zip(is_outside, config.COUNTING_LINE_LANES):
            if check_line and ((not lanes) or lane_i in lanes):
                vehicle_leaving = True
                break

        if vehicle_leaving:
            track.leaving_lane_i = lane_i
            self.tracks_leaving += [track]
            self.tracks.remove(track)

        logging.debug(f"{config.LABELS[track.label_i]} is leaving via \
                        {config.LANE_LABELS[lane_i]}")

    def handle_broken(self, track, config):
        if track.miss_count > config.REMOVE_AFTER_FRAMES:
            self.tracks.remove(track)
        else:
            track.miss_count += 1
            # track.update_missed(config=config)

    def create_tracks(self, bboxes, frame, config):
        '''
        Create tracks for unassigned bboxes that have entered
        '''

        for i, bbox in enumerate(bboxes):
            logging.debug(f"Detected---------{i}------{config.LABELS[bbox.get_label()]}, " +
                          f"{bbox.c:.2f}, ymax = {bbox.ymax:.2f}, xmax = {bbox.xmax:.2f}")

            '''
            Box should have high confidence
            '''
            if bbox.c < config.START_TRACK_THRESHOLD:
                continue

            '''
            All four corners of bbox should be inside the tracking region
            '''
            start_track_dot = np.einsum('lc,pc->lp',
                                        # (lines, 3)
                                        config.PROJ_START_TRACK_LINES,
                                        bbox.proj_corners)  # (4,3)

            if not np.all(start_track_dot < 0):
                continue

            '''
            Representative point should be inside ANY lane
            '''
            lane_dot = np.einsum('aic,c->ai',
                                 # (lanes, lines, coords)
                                 config.PROJ_LANE_LINES,
                                 bbox.proj_point)  # (coords)

            inside_lane = lane_dot[..., 0] * lane_dot[..., 1] < 0  # (lanes)

            if not np.any(inside_lane):
                continue

            self.tracks += [Track(bbox=bbox,
                                  frame=frame,
                                  config=config)]

            logging.debug(f"{config.LABELS[bbox.get_label()]}, " +
                          f"{bbox.c:.2f} is entering, creating track")

    def reset(self):
        self.tracks = []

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
