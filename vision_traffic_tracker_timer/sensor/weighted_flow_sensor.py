'''
Counts vehicles, weights flows, finds phase flows, takes moving average
'''

import cv2
import numpy as np
import copy

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Weighted_Flow_Sensor:
    def __init__(self,
                 cnn,
                 tracker,
                 config
                 ):
        self.cnn = cnn
        self.tracker = tracker
        self.num_cycles = 0

    def after_frame(self, frame, way_n, num_frames, config):
        '''
        Gamma correction
        '''
        frame_gamma = copy.deepcopy(frame)
        frame_gamma = 255 * (frame_gamma/255)**(1/config.GAMMA)
        frame_gamma = frame_gamma.astype(np.uint8)

        bboxes = self.frame_to_bboxes(frame=frame_gamma, config=config)

        # '''
        # Enlarge motorbikes
        # '''
        # for bbox in bboxes:
        #     if np.argmax(bbox.classes) == 0:
        #         x = (bbox.xmax + bbox.xmin)/2
        #         w = (bbox.xmax - bbox.xmin)
        #         w *= 2
        #         bbox.xmax = x + w/2
        #         bbox.xmin = x - w/2

        self.tracker.associate(bboxes=bboxes,
                               config=config)
        if config.SHOW_TRACKING:
            frame = self.tracker.draw_tracking(frame, bboxes,
                                               LABELS=self.cnn.LABELS,
                                               lanes = config.LANES[way_n].values(),
                                               config=config)  # self.cnn.LABELS
        self.update_lane_measures(way_n=way_n, config=config)

        return frame

    def frame_to_bboxes(self, frame, config):

        if frame is None:
            return 'Empty frame'

        frame = cv2.resize(frame, (config.W_NN_INPUT, config.H_NN_INPUT))
        return self.cnn.predict(image=frame)

    def update_lane_measures(self, way_n, config):
        for track in self.tracker.tracks_leaving:

            '''
            Hold ghost tracks to prevent double counting
            '''

            if track.left_count > config.GHOST_BOX_DURATIONS[track.label_i]:
                print("Label:    ", config.LABELS[track.label_i])
                self.tracker.tracks_leaving.remove(track)
                continue

            elif track.left_count == 0:
                x_center = (track.bbox_last.xmax + track.bbox_last.xmin)/2

                for lane in config.LANES[way_n].values():
                    if lane.is_leaving_via(xmax=track.bbox_last.xmax, x_center=x_center, config=config):
                        lane.cycle_measure += config.PCU[track.label_i]

            track.left_count += 1

    def after_cycle(self, config):
        self.update_measures(config=config)

        print('measures: ', [p.cycle_measure for p in config.PHASES])
        print('smooth measures: ', [p.smooth_measure for p in config.PHASES])

        for way_n in config.LANES.keys():
            for lane_n in config.LANES[way_n].keys():
                print(way_n, lane_n, config.LANES[way_n][lane_n].cycle_measure)

    def update_measures(self, config):
        for phase in config.PHASES:
            phase.get_critical_measure()
            phase.get_smooth_measure(config=config)

    def after_video(self):
        self.tracker.reset()
