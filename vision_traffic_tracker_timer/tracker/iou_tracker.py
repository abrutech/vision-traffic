'''
IOU based tracker that tracks vehicles,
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
        '''
        Initiate visual tracker
        '''
        bbox_xywh = bbox.get_int_xywh(HEIGHT=config.H_NN_INPUT,
                                      WIDTH=config.W_NN_INPUT)
        self.visual_tracker = config.TRACKER_CREATE()
        self.visual_tracker.init(frame, bbox_xywh)

        self.bbox = copy.deepcopy(bbox)
        self.bbox_cnn = self.bbox
        self.bbox_visual = None
        self.archive = [bbox]  # To draw the track only

        self.miss_count = 0
        self.left_count = 0

        self.cum_confidences = bbox.c * bbox.classes  # Numpy array
        self.confidence = bbox.c * bbox.score
        self.label_i = bbox.label

        self.deltas_meters = [[None, None]]*config.NUM_LAST_VELOCITY_FRAMES
        self.point_old_warped = cv2.perspectiveTransform(np.float32([[bbox.point]]),
                                                         config.MAP_MATRIX)[0]

        self.velocity_kmph = 0
        self.time_headway_s = 0
        self.space_headway_m = 0
        self.prev_vehicle_index = 0

    def visual_update(self, frame, config):
        '''
        Try to use the fast tracker to predict.
        If fails, use the accurate trackert to predict and reinitialize the fast one
        '''
        bbox_found, bbox_xywh = self.visual_tracker.update(frame)

        bbox = copy.deepcopy(self.bbox)
        bbox.set_int_xywh(xywh=bbox_xywh,
                          HEIGHT=config.H_NN_INPUT,
                          WIDTH=config.W_NN_INPUT)
        self.set_info(bbox=bbox, is_detect=False, config=config)

        return bbox_found

    def detection_update(self, bbox, frame, iou, config):
        '''
        Re-Initiate visual tracker if box has strayed too much
        '''
        if iou < config.DETECTION_INITIALIZE_THRESHOLD:
            bbox_xywh = bbox.get_int_xywh(HEIGHT=config.H_NN_INPUT,
                                          WIDTH=config.W_NN_INPUT)
            self.visual_tracker.init(frame, bbox_xywh)

        self.set_info(bbox=bbox, is_detect=True, config=config)

    def set_info(self, bbox, is_detect, config):

        self.archive += [self.bbox]  # To draw the track only
        self.bbox = copy.deepcopy(bbox)

        point_new_warped = cv2.perspectiveTransform(np.float32([[bbox.point]]),
                                                    config.MAP_MATRIX)[0]

        delta_warped = (point_new_warped-self.point_old_warped) / \
            (self.miss_count+1)
        delta_meters = delta_warped/config.PIXELS_PER_METER

        self.deltas_meters.pop(0)
        self.deltas_meters += [delta_meters]

        self.point_old_warped = point_new_warped

        if is_detect:
            self.bbox_cnn = self.bbox
        else:
            self.bbox_visual = self.bbox

        self.miss_count = 0
        self.LABELS = config.LABELS

        '''
        The class confidences (scaled by object confidence) are accumulated
        along the track for better prediction.
        '''
        if is_detect:
            self.cum_confidences += bbox.c * bbox.classes  # Numpy array
            self.confidence = np.max(self.cum_confidences) / \
                np.sum(self.cum_confidences)
            self.label_i = np.argmax(self.cum_confidences)

    @property
    def label_text(self):
        return self.LABELS[self.label_i]


class IOU_Tracker:
    def __init__(self):
        self.tracks = []
        self.tracks_leaving = []

    def track(self, bboxes, frame, is_detect, config):
        '''Deepcopy to keep the original boxes intact for drawing'''
        bboxes = copy.deepcopy(bboxes)

        for track in self.tracks:
            '''Remove tracks that leave through top'''
            if track.bbox.ymax < config.Y_MIN_RATIO:
                if config.PRINT_DEBUG_LOG:
                    print(f"Removing {track.label_text}: outside ymax")

                self.tracks.remove(track)
                continue

            bbox_found = track.visual_update(frame=frame, config=config)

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
            '''
            Delete boxes that has not entered
            '''
            if bbox_check.ymax < config.Y_MIN_RATIO:
                bboxes.remove(bbox_check)
                continue

            iou = IOU_Tracker.bbox_iou(track.bbox, bbox_check)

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
        If the vehicle leaves through bottom or left, add it to left_tracks
        '''
        vehicle_leaving = track.bbox.ymax > config.Y_MAX_END_RATIO or track.bbox.xmax > config.X_MAX_END_RATIO
        if vehicle_leaving:
            self.tracks_leaving += [track]
            self.tracks.remove(track)

            if config.PRINT_DEBUG_LOG:
                print(f"{config.LABELS[track.label_i]} is leaving")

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
            if config.PRINT_DEBUG_LOG:
                print(f"Detected---------{i}------{config.LABELS[bbox.get_label()]}, " +
                      f"{bbox.c:.2f}, ymax = {bbox.ymax:.2f}, xmax = {bbox.xmax:.2f}")

            if bbox.ymax > config.Y_MIN_RATIO and bbox.ymax < config.Y_MAX_START_RATIO and bbox.xmax < config.X_MAX_START_RATIO:
                if config.PRINT_DEBUG_LOG:
                    print(f"ymax {bbox.ymax:.2f} above" +
                          f"{config.Y_MIN_RATIO:.2f} and " +
                          f"ymax {bbox.ymax:.2f} below " +
                          f"{config.Y_MAX_START_RATIO: .2f} and " +
                          f"ymax {bbox.xmax: .2f} below {config.X_MAX_START_RATIO: .2f}")

                if bbox.c > config.START_TRACK_THRESHOLD:
                    if config.PRINT_DEBUG_LOG:
                        print(f"conf {bbox.c:.2f} above " +
                              f"{config.START_TRACK_THRESHOLD:.2f}")

                    self.tracks += [Track(bbox=bbox,
                                          frame=frame,
                                          config=config)]

                    if config.PRINT_DEBUG_LOG:
                        print(f"{config.LABELS[bbox.get_label()]}, " +
                              f"{bbox.c:.2f} is entering, creating track")

    def reset(self):
        self.tracks = []

    def draw_tracking(self, frame,
                      bboxes,
                      lanes,
                      config,
                      LABELS=None):
        frame = cv2.resize(frame, (config.W_SHOW, config.H_SHOW))

        if config.SHOW_REGIONS:
            cv2.rectangle(frame,
                          (0, config.Y_MIN),
                          (config.X_MAX_END, config.Y_MAX_END),
                          config.COLOR_REGIONS,
                          config.LINE_THICKNESS)
            cv2.rectangle(frame,
                          (0, config.Y_MIN),
                          (config.X_MAX_START, config.Y_MAX_START),
                          config.COLOR_REGIONS,
                          config.LINE_THICKNESS)
        if config.SHOW_LANES:
            for lane in lanes:
                cv2.line(frame,
                         (int(config.W_SHOW * lane.x_limits[0]), 0),
                         (int(config.W_SHOW *
                              lane.x_limits[0]), config.W_SHOW-1),
                         config.COLOR_LANES,
                         config.LINE_THICKNESS)
                cv2.line(frame,
                         (int(config.W_SHOW * lane.x_limits[1]), 0),
                         (int(config.W_SHOW *
                              lane.x_limits[1]), config.W_SHOW-1),
                         config.COLOR_LANES,
                         config.LINE_THICKNESS)

        def get_b_center(bbox, config):
            x, y = bbox.point
            x = int(x * config.W_SHOW)
            y = int(y * config.H_SHOW)
            return x, y

        def draw_bbox(frame,
                      bbox,
                      color,
                      text='',
                      thickness=config.LINE_THICKNESS):

            xmin = int(bbox.xmin * config.W_SHOW)
            ymin = int(bbox.ymin * config.H_SHOW)
            xmax = int(bbox.xmax * config.W_SHOW)
            ymax = int(bbox.ymax * config.H_SHOW)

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
                        thickness//2)

        for track in self.tracks_leaving:

            if len(track.archive):
                '''
                GHOST BOXES (White)
                '''
                text = f"{LABELS[track.label_i]}"

                if track.velocity_kmph != 0:
                    text += f", {track.velocity_kmph} kmph, {track.time_headway_s:.2f} s"

                if config.SHOW_BBOX_GHOST:
                    if track.left_count > 0:
                        draw_bbox(frame,
                                  bbox=track.archive[-1],
                                  color=(255, 255, 255),
                                  thickness=config.LINE_THICKNESS*2,
                                  text=text)
                        continue
                '''
                LEAVING TRACKS
                '''
                if config.SHOW_BBOX_LEAVING:
                    draw_bbox(frame,
                              bbox=track.archive[-1],
                              color=config.COLOR_BBOX_COUNTED,
                              thickness=config.LINE_THICKNESS*2,
                              text=text)
                    if config.SHOW_TRACK:
                        for i in range(len(track.archive)):
                            if i != len(track.archive)-1:
                                c1 = get_b_center(track.archive[i],
                                                  config=config)
                                c2 = get_b_center(track.archive[i+1],
                                                  config=config)
                                cv2.line(frame,
                                         c1, c2,
                                         config.COLOR_BBOX_COUNTED,
                                         config.LINE_THICKNESS*2)

        for track in self.tracks:
            if len(track.archive):
                if config.SHOW_TRACK:

                    # draw_bbox(frame,
                    #           bbox=track.bbox,
                    #           color=config.COLOR_TRACK)

                    if track.miss_count:
                        COLOR_TRACK = config.COLOR_TRACK_BROKEN
                    else:
                        COLOR_TRACK = config.COLOR_TRACK

                    for i in range(len(track.archive)):
                        if i != len(track.archive)-1:
                            c1 = get_b_center(track.archive[i], config=config)
                            c2 = get_b_center(
                                track.archive[i+1], config=config)
                            cv2.line(frame, c1, c2, COLOR_TRACK, 2)

                    text = LABELS[track.label_i] + ' ' + \
                        '{:.2f}'.format(track.confidence)

                if config.SHOW_BBOX_VISUAL:
                    if track.bbox_visual is not None:
                        draw_bbox(frame,
                                  bbox=track.bbox_visual,
                                  color=config.COLOR_BBOX_VISUAL)
                    else:
                        if config.PRINT_DEBUG_LOG:
                            print("No Visual box for: ",
                                  config.LABELS[track.bbox.label], track.bbox.c)

        if config.SHOW_BBOX_DETECTED:
            for bbox in bboxes:
                text = LABELS[bbox.get_label()] + ' ' + \
                    '{:.2f}'.format(bbox.c)

                draw_bbox(frame,
                          bbox=bbox,
                          color=config.COLOR_BBOX_DETECTED,
                          text=text)

        return frame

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
