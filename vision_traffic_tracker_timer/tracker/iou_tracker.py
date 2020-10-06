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

            if config.PRINT_DEBUG_LOG:
                print(f"{config.LABELS[track.label_i]} is leaving via ",
                      config.LANE_LABELS[lane_i])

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

        def get_b_center(bbox, config):
            x, y = bbox.proj_point[0:2]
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

            x, y = bbox.proj_point[0:2]

            cv2.circle(frame,
                       (int(x*config.W_SHOW), int(y*config.H_SHOW)),
                       radius=0,
                       color=color,
                       thickness=thickness)

        def draw_proj_line(frame,
                           proj_line,
                           color,
                           thickness=config.LINE_THICKNESS):

            a, b, c = proj_line

            '''
            Handle horizontal and vertical lines
            '''

            if a == 0:
                p1 = (0, -c/b)
                p2 = (1, -c/b)
            elif b == 0:
                p1 = (-c/a, 0)
                p2 = (-c/a, 1)
            else:              # default: set x,y = 0
                p1 = (0, -c/b)
                p2 = (-c/a, 0)

            '''
            Handle lines with negative intercepts
            '''

            if p1[1] < 0:  # was obtained by setting x=0. Hence set x=1
                p1 = (1, -(c+a)/b)

            if p2[0] < 0:  # was obtained by setting y=0. Hence set y=1
                p2 = (-(c+b)/a, 1)

            p1 = (int(p1[0] * config.W_SHOW), int(p1[1] * config.H_SHOW))
            p2 = (int(p2[0] * config.W_SHOW), int(p2[1] * config.H_SHOW))

            cv2.line(frame,
                     p1,
                     p2,
                     color=color,
                     thickness=thickness)

        if config.SHOW_TRACKING_REGIONS:
            for proj_line in config.PROJ_COUNTING_LINES:
                draw_proj_line(frame=frame,
                               proj_line=proj_line,
                               color=config.COLOR_COUNTING_LINES)

            for proj_line in config.PROJ_START_TRACK_LINES:
                draw_proj_line(frame=frame,
                               proj_line=proj_line,
                               color=config.COLOR_START_TRACKING_LINES)

        if config.SHOW_LANES:
            for lane_lines in config.PROJ_LANE_LINES:
                for proj_line in lane_lines:
                    draw_proj_line(frame=frame,
                                   proj_line=proj_line,
                                   color=config.COLOR_LANES)

        for track in self.tracks_leaving:
            if len(track.archive):
                '''
                GHOST BOXES (White)
                '''
                text = f"{LABELS[track.label_i]} {config.LANE_LABELS[track.leaving_lane_i]}, {track.time_headway_s:.1f}s"

                if track.velocity_kmph != 0:
                    text += f" {track.velocity_kmph} kmph"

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

                    draw_bbox(frame,
                              bbox=track.predicted_bbox,
                              color=config.COLOR_BBOX_PREDICTED)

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
