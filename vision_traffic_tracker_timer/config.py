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
        self.PRINT_DEBUG_LOG = False
        self.SHOW_TRACKING = True
        self.SAVE_TRACKING_VIDEO = True
        self.SAVE_TRACKING_FRAMES = True
        self.SAVE_WARPED_FRAMES = False

        self.FRAME_STREAM_PREFIX = 'data/frames_input/debug_'
        self.FRAME_STREAM_POSTFIX = '.jpg'
        self.FRAME_STREAM_i = 1
        self.FRAME_STREAM_SAVE_PREFIX = 'data/log/tracked_frames/'

        self.SHOW_TRACK = True
        self.SHOW_DETECTIONS = True
        self.SHOW_BBOX_VISUAL = True
        self.SHOW_BBOX_LEAVING = True
        self.SHOW_BBOX_GHOST = False
        self.SHOW_COUNTING_LINES = True
        self.SHOW_LANES = True

        self.MQTT_PUBLISH = False

        self.VIDEO_CONFIG_PATH = 'data/video_input/videos_config.json'
        self.LOG_PATH = 'data/log/'
        self.DETECTION_FPS = 24
        self.TRACKING_FPS = 24  # must be a multiple of detection_fps
        self.H_SHOW = 480
        self.W_SHOW = 640

        self.COLOR_LANES = (0, 255, 0)
        self.COLOR_COUNTING_LINES = (0, 0, 255)
        self.COLOR_START_TRACKING_LINES = (255, 0, 255)
        self.COLOR_BBOX_DETECTED = (0, 255, 0)
        self.COLOR_BBOX_VISUAL = (255, 0, 255)
        self.COLOR_BBOX_PREDICTED = (255, 0, 255)
        self.COLOR_BBOX_COUNTED = (255, 0, 0)
        self.COLOR_TRACK = (0, 255, 255)
        self.COLOR_TRACK_BROKEN = (0, 0, 0)

        self.IS_MAPPING = False
        self.PIXELS_PER_METER = 100
        self.MAP_MATRIX = np.identity(3, dtype=np.float32)  # [0,1] -> ppm
        self.WARP_MATRIX = np.identity(3, dtype=np.float32)  # [0,1] -> ppm
        self.H_WARPED = None
        self.W_WARPED = None

        self.NUM_LAST_VELOCITY_FRAMES = 10

        self.STREAM_NAME = None
        self.FLOW_DIRECTION = None
        self.COUNT_DIR_CHECK_POINT = np.array([0.5, 7/8, 1])
        self.START_TRACK_OFFSET = 1/20
        self.IOU_TRACKING_THRESHOLD = 0.2
        self.DOUBLE_IOU_THRESHOLD = 0.5
        self.START_TRACK_THRESHOLD = 0.3
        self.DETECTION_INITIALIZE_THRESHOLD = 0.9
        self.REMOVE_AFTER_FRAMES = 3
        self.MISSED_BBOX_ENLARGE_FACTOR = 1.5
        self.SPEED_FACTOR_X = 1
        self.SPEED_FACTOR_Y = 1.5
        self.GHOST_BOX_DURATIONS_SECONDS = [0.2, 0.3, 0.3, 0.5]
        self.GHOST_BOX_DURATIONS_FRAMES = np.int32(
            np.array(self.GHOST_BOX_DURATIONS_SECONDS) * self.TRACKING_FPS)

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

        self.LANE_LABELS = None
        self.PROJ_LANE_LINES = None
        self.PROJ_COUNTING_LINES = None
        self.PROJ_START_TRACK_LINES = None
        self.COUNTING_LINE_LANES = None

        self.SQL_DB_PATH_PREFIX = 'data/log/db/'
        self.SQL_CONN = None
        self.SQL_CURSOR = None

        self.num_cycles = 0

    @ property
    def LINE_THICKNESS(self):
        return max([self.H_SHOW/500, 1])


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

    def __init__(self, name, phase=-1, adjustment=1, line_points=None, counts=None, type_counts=[]):
        self.name = name
        self.phase = phase
        self.adjustment = adjustment
        self.line_points = line_points

        self.cycle_measure = 0
        self.counts = counts
        self.type_counts = type_counts
        self.prev_vehicle_label_text = ''
        self.prev_vehicle_timestamp_s = 0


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
