'''
Creates a configuration object which is then imported and passed to all functions.
Config object can be modified by the user (manually or via GUI)
'''

import cv2
import numpy as np

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Config():
    def __init__(self):
        self.DEBUG = False
        self.PRINT_DEBUG_LOG = False
        self.SHOW_TRACKING = True
        self.SAVE_TRACKING_VIDEO = True
        self.SAVE_TRACKING_FRAMES = True

        self.FRAME_STREAM_PREFIX = 'data/frames_input/debug_'
        self.FRAME_STREAM_POSTFIX = '.jpg'
        self.FRAME_STREAM_i = 1
        self.FRAME_STREAM_SAVE_PREFIX = 'data/log/tracked_frames/'

        self.SHOW_TRACK = True
        self.SHOW_BBOX_DETECTED = True
        self.SHOW_BBOX_VISUAL = True
        self.SHOW_BBOX_LEAVING = True
        self.SHOW_BBOX_GHOST = False
        self.SHOW_REGIONS = True
        self.SHOW_LANES = True

        self.MQTT_PUBLISH = False

        self.VIDEO_CONFIG_FILE = 'data/video_input/videos.txt'
        self.LOG_PATH = 'data/log/'
        self.DETECTION_FPS = 0.75
        self.TRACKING_FPS = 6  # must be a multiple of detection_fps
        self.H_SHOW = 480
        self.W_SHOW = 640

        self.COLOR_LANES = (0, 255, 0)
        self.COLOR_REGIONS = (0, 0, 255)
        self.COLOR_BBOX_DETECTED = (0, 255, 0)
        self.COLOR_BBOX_VISUAL = (255, 0, 255)
        self.COLOR_BBOX_COUNTED = (255, 0, 0)
        self.COLOR_TRACK = (0, 255, 255)
        self.COLOR_TRACK_BROKEN = (0, 0, 0)
        self.LINE_THICKNESS = 1

        self.IS_MAPPING = False
        self.PIXELS_PER_METER = 100
        self.MAP_MATRIX = np.identity(3, dtype=np.float32)  # [0,1] -> ppm
        self.WARP_MATRIX = np.identity(3, dtype=np.float32)  # [0,1] -> ppm
        self.POINTS_IN = None  # [0,1]
        self.W_ROAD_METERS = None
        self.H_ROAD_METERS = None
        self.H_WARPED = None
        self.W_WARPED = None

        self.NUM_LAST_VELOCITY_FRAMES = 10

        self.Y_MIN_RATIO = 0
        self.Y_MAX_START_RATIO = 15/16
        self.X_MAX_START_RATIO = 14/16
        self.Y_MAX_END_RATIO = 31/32
        self.X_MAX_END_RATIO = 31/32
        self.IOU_TRACKING_THRESHOLD = 0.2
        self.DOUBLE_IOU_THRESHOLD = 0.5
        self.START_TRACK_THRESHOLD = 0.3
        self.DETECTION_INITIALIZE_THRESHOLD = 0.7
        self.REMOVE_AFTER_FRAMES = 3
        self.MISSED_BBOX_ENLARGE_FACTOR = 1.5
        self.SPEED_FACTOR_X = 1
        self.SPEED_FACTOR_Y = 1.5
        self.GHOST_BOX_DURATIONS = [3, 3, 4, 15]

        '''
        Visual Tracker choices:
        # Mosse: init:   3.7 ms, update: 545 us - Less accurate
        # KCF  : init:  1.55 ms, update: 536 us - Somewhat accurate
        # CSRT : init:  46.9 ms, update: 550 us - Most accurate
        '''
        self.TRACKER_CREATE = cv2.TrackerCSRT_create

        self.PCU = [0.6, 0.9, 1.1, 2.3]
        self.AVG_CYCLES = 1
        self.GREEN_MAX = 27
        self.GREEN_MIN = 7
        self.GREEN_DELTA = 50  # 20
        self.MIN_TOTAL_MEASURE = 5  # vehicles per minute

        self.GAMMA = 2.2
        self.WEIGHTS_PATH = 'cnn/yolov2_weights_oct.h5'
        self.LABELS = ['motorbike', 'three-wheeler', 'car', 'truck']
        self.W_NN_INPUT = 384
        self.H_NN_INPUT = 384
        self.OBJ_THRESHOLD = 0.2
        self.NMS_THRESHOLD = 0.3
        self.ANCHORS = [0.57273, 0.677385, 1.87446, 2.06253,
                        3.33843, 5.47434, 7.88282, 3.52778, 9.77052, 9.16828]

        self.LANES = {
            'n': {
                'r': Lane(name='r',
                          phase=0,
                          adjustment=1,
                          x_limits=(11/384, 121/384)),

                'u1': Lane(name='c',
                           phase=0,
                           adjustment=1,
                           x_limits=(121/384, 209/384)),

                'u2': Lane(name='c',
                           phase=0,
                           adjustment=1,
                           x_limits=(209/384, 297/384)),

                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(297/384, 383/384)),

            },
            'e': {
                'r': Lane(name='r',
                          phase=3,
                          adjustment=1,
                          x_limits=(69/384, 167/384)),

                'u': Lane(name='u',
                          phase=2,
                          adjustment=1,
                          x_limits=(167/384, 291/384)),

                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(291/384, 383/384))
            },
            's': {
                'r': Lane(name='r',
                          phase=1,
                          adjustment=1,
                          x_limits=(58/384, 150/384)),

                'u1': Lane(name='u1',
                           phase=1,
                           adjustment=1,
                           x_limits=(150/384, 244/384)),

                'u2': Lane(name='u2',
                           phase=1,
                           adjustment=1,
                           x_limits=(244/384, 338/384)),

                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(338/384, 383/384))
            },
            'w': {
                'r': Lane(name='r',
                          phase=3,
                          adjustment=1,
                          x_limits=(83/384, 176/384)),

                'u': Lane(name='u',
                          phase=2,
                          adjustment=1,
                          x_limits=(176/384, 268/384)),

                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(268/384, 383/384))
            }
        }

        self.PHASES = [
            Phase(
                LANE_GROUPS=[
                    Lane_Group(LANES=[self.LANES['s']['u1']],
                               FACTORS=[1]),
                    Lane_Group(LANES=[self.LANES['s']['u2']],
                               FACTORS=[1]),
                    Lane_Group(LANES=[self.LANES['s']['r']],
                               FACTORS=[1])
                ],
                GREEN_STATIC=17),

            Phase(
                LANE_GROUPS=[
                    Lane_Group(LANES=[self.LANES['n']['u1']],
                               FACTORS=[1]),
                    Lane_Group(LANES=[self.LANES['n']['u2']],
                               FACTORS=[1]),
                    Lane_Group(LANES=[self.LANES['n']['r']],
                               FACTORS=[1])
                ],
                GREEN_STATIC=12),

            Phase(
                LANE_GROUPS=[
                    Lane_Group(LANES=[self.LANES['w']['u']],
                               FACTORS=[1]),
                    Lane_Group(LANES=[self.LANES['e']['u']],
                               FACTORS=[1]),
                ],
                GREEN_STATIC=17),

            Phase(
                LANE_GROUPS=[
                    Lane_Group(LANES=[self.LANES['w']['r']],
                               FACTORS=[1]),
                    Lane_Group(LANES=[self.LANES['e']['r']],
                               FACTORS=[1]),
                ],
                GREEN_STATIC=7),
        ]

        # TODO : Opposing flows - Through Equivalent Volume

        self.num_cycles = 0
        self.set_param()

    def set_param(self):
        self.NUM_PHASES = len(self.PHASES)
        self.GREEN_TOTAL = sum([phase.GREEN_STATIC for phase in self.PHASES])

        assert self.GREEN_MIN < (
            self.GREEN_TOTAL / self.NUM_PHASES) < self.GREEN_MAX

        self.Y_MIN = int(self.H_SHOW * self.Y_MIN_RATIO)
        self.Y_MAX_START = int(self.H_SHOW * self.Y_MAX_START_RATIO)
        self.X_MAX_START = int(self.W_SHOW * self.X_MAX_START_RATIO)
        self.Y_MAX_END = int(self.H_SHOW * self.Y_MAX_END_RATIO)
        self.X_MAX_END = int(self.W_SHOW * self.X_MAX_END_RATIO)


class Line:
    def __init__(self, p1, p2):
        self.set_m_c(p1, p2)

    def is_less(self, p):
        x, y = p
        return x <= self.m * y + self.c

    def set_m_c(self, p1, p2):
        self.points = p1, p2
        x1, y1 = p1
        x2, y2 = p2
        self.m = (x1-x2)/(y1-y2)  # delta(y)/delta(x)
        self.c = x1 - self.m*y1


class Lane:
    '''
    ATTRIBUTES
    - phase         : to which phase this lane belongs to
    - x_limits      : (xmin, xmax) range of this lane
    - measure       : flow or density or anything that we measure
    - cycle_measure : updated every frame, reset at end of cycle

    NOTE
    * After each frame, cycle_measure is updated by Tracker.update_cycle_measure(bboxes)
    * After each cycle, all measures are updated and cycle_measures reset by Tracker.update_measures()

    METHODS
    - add_to_temp:  Updates cycle_measure of this lane IF bbox belongs here
    '''

    def __init__(self, name, phase=-1, adjustment=1, x_limits=None, counts=None, type_counts=[]):
        self.name = name
        self.phase = phase
        self.adjustment = adjustment
        self.x_limits = min(x_limits), max(x_limits)
        self.cycle_measure = 0
        self.counts = counts
        self.type_counts = type_counts

    def is_leaving_via(self, xmax, x_center, config):
        if self.name == 'l':
            if xmax > config.X_MAX_END_RATIO:
                # print('lane', 'l')
                return True
        else:
            if self.x_limits[0] <= x_center <= self.x_limits[1]:
                return True
                # print('lane', lane.name)


class Lane_Group:
    def __init__(self, LANES, FACTORS):
        self.LANES = LANES
        self.FACTORS = FACTORS
        self.cycle_measure = 0

        assert len(LANES) == len(FACTORS)

    def get_cycle_measure(self):
        '''
        Eg:
        Flow of a lane group = "u1 + u2 + 0.5 * r"
        u1, u2, r are already weighted by the lane adjustments
        '''
        self.cycle_measure = 0

        for i, lane in enumerate(self.LANES):
            self.cycle_measure += lane.cycle_measure * self.FACTORS[i]

        return self.cycle_measure


class Phase:
    def __init__(self, LANE_GROUPS, GREEN_STATIC):
        self.LANE_GROUPS = LANE_GROUPS
        self.GREEN_STATIC = GREEN_STATIC
        self.cycle_critical_pcu = 0
        self.cycle_measure = 0
        self.cycle_ratio = 0
        self.smooth_measure = 0
        self.green_dynamic = GREEN_STATIC

    def get_critical_measure(self):
        '''
        Critical flow is max flow among cycles
        '''
        # Get PCU weighted critical count
        self.cycle_critical_pcu = max([group.get_cycle_measure()
                                       for group in self.LANE_GROUPS])
        '''
        Get criical flow. Two possible ways:

        1. Divide counts by cycle time (or not divide at all). 
            * Corresponds to hourly volumes through the lanes.
        2. Divide counts by last green time.
            * Corresponds to actual dynamic flows through the lanes.

        Pros & Cons:
            * (1) is as in webster's method. Suitable for static timing
              because phase timing doesn't change throughout the day.
            * But when dynamically done in a scenario where two phases (A,B) 
              are equally congested, phase (A) that got highest time in
              last cycle would have allowed more vehicles. 
            * Then (1) would allocate more time to (A), which would
              result in (A) sending more vehicles and (B) forming a snake.
              In next cycle (A) gets even more time.
            * Hence (1) is divergent.

            * (2) would allocate equal ratios to (A) and (B) if flows are equal.
            * If a phase (C) gets more time and does not send propotionally more 
              vehicles, its time would get reduced. 
            * (2) gives error correction, but oscillations are possible.
        '''
        self.cycle_measure = self.cycle_critical_pcu / self.green_dynamic

        return self.cycle_measure

    def get_smooth_measure(self, config):
        config.num_cycles += 1
        '''
        Moving average across cycles
        '''
        self.smooth_measure += (self.cycle_measure - self.smooth_measure) / \
            min(config.num_cycles, config.AVG_CYCLES)


# --------------------------------------------------------
config = Config()
