'''
Counts vehicles, weights flows, finds phase flows, takes moving average
'''

import cv2
import numpy as np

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
        self.phase_measures = [0] * config.NUM_PHASES
        self.way_measures = {}       # IOT

        self.cnn = cnn
        self.tracker = tracker
        self.num_cycles = 0

    def frame_to_bboxes(self, frame, config):

        if frame is None:
            return 'Empty frame'

        frame = cv2.resize(frame, (config.W_NN_INPUT, config.H_NN_INPUT))
        return self.cnn.predict(image=frame)

    def update_lane_measures(self, way_n, config):
        for track in self.tracker.tracks_leaving:
            x_center = (track.bbox_last.xmax + track.bbox_last.xmin)/2

            for lane in config.LANES[way_n].values():

                if lane.is_leaving_via(xmax=track.bbox_last.xmax, x_center=x_center, config=config):
                    lane.cycle_measure += config.PCU[track.label_i]

        self.tracker.tracks_leaving = []

    # def update_measures(self, config):
    #     self.num_cycles += 1
    #     for way in config.LANES.values():
    #         for lane in way.values():
    #             '''
    #             Moving average:
    #             average = average + (value - average) / min(counter, FACTOR)

    #             FACTOR = 1 ---> only this sample (cycle)
    #             As FACTOR increases, avg is sensitive to the older values

    #             stackoverflow.com/questions/12636613
    #             '''
    #             lane.measure += (lane.cycle_measure - lane.measure) / \
    #                 min(self.num_cycles, config.AVG_CYCLES)
    #             lane.cycle_measure = 0

    # def update_phase_measures(self, config):
    #     self.phase_measures = [0]*config.NUM_PHASES
    #     for way_n in config.LANES.keys():
    #         for lane_n in config.LANES[way_n].keys():
    #             lane = config.LANES[way_n][lane_n]
    #             phase = lane.phase

    #             if phase != -1:
    #                 self.phase_measures[phase] += lane.measure

    def after_frame(self, frame, way_n, num_frames, config):
        '''
        Gamma correction
        '''
        frame = 255 * (frame/255)**(1/config.GAMMA)
        frame = frame.astype(np.uint8)

        bboxes = self.frame_to_bboxes(frame=frame, config=config)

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
                               way_n=way_n,
                               config=config)
        frame = self.tracker.draw_tracking(frame, way_n, bboxes,
                                           LABELS=self.cnn.LABELS,
                                           config=config)  # self.cnn.LABELS
        self.update_lane_measures(way_n=way_n, config=config)

        return frame

    def update_measures(self, config):
        for phase in config.PHASES:
            phase.get_critical_measure()
            phase.get_smooth_measure(config=config)

    def after_video(self):
        self.tracker.reset()

    def after_cycle(self, config):
        self.update_measures(config=config)

        for i, phase in enumerate(config.PHASES):
            print(i, phase.cycle_measure)
            print(i, phase.smooth_measure)

        for way_n in config.LANES.keys():
            for lane_n in config.LANES[way_n].keys():
                print(way_n, lane_n, config.LANES[way_n][lane_n].cycle_measure)
