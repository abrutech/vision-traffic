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


# --------------------------------------------------------
config = Config()
