'''
Creates a configuration object which is then imported and kept in all classes.
'''

import cv2
import numpy as np
import json

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Config():
    '''
    Supposed to be set before starting. Not to be changed in the middle of the operation.
    '''

    def __init__(self):
        '''
        CONFIG OPERATION
        '''
        self.STREAM_CONFIG_PATH = 'data/video_input/videos_config.json'
        self.LOG_PATH = 'data/log/'

        '''
        CONFIG VISUAL DEBUGGING
        '''
        self.H_SHOW = 480
        self.W_SHOW = 640
        self.SHOW_TRACKING = True
        self.SAVE_TRACKING_VIDEO = True
        self.SAVE_TRACKING_FRAMES = True
        self.SAVE_WARPED_FRAMES = False
        self.SHOW_TRACK = True
        self.SHOW_DETECTIONS = True
        self.SHOW_BBOX_LEAVING = True
        self.SHOW_BBOX_GHOST = False
        self.SHOW_COUNTING_LINES = True
        self.SHOW_LANES = True
        self.COLOR_LANES = (0, 255, 0)
        self.COLOR_COUNTING_LINES = (0, 0, 255)
        self.COLOR_START_TRACKING_LINES = (255, 0, 255)
        self.COLOR_BBOX_DETECTED = (0, 255, 0)
        self.COLOR_BBOX_PREDICTED = (255, 0, 255)
        self.COLOR_BBOX_COUNTED = (255, 0, 0)
        self.COLOR_TRACK = (0, 255, 255)
        self.COLOR_TRACK_BROKEN = (0, 0, 0)

        '''
        CONFIG FRAME BY FRAME DEBUGGING
        '''
        self.FRAME_STREAM_PREFIX = 'data/frames_input/debug_'
        self.FRAME_STREAM_POSTFIX = '.jpg'
        self.FRAME_STREAM_i = 1
        self.FRAME_STREAM_SAVE_PREFIX = 'data/log/tracked_frames/'

        '''
        CONFIG DETECTION
        '''
        self.GAMMA = 2.2
        self.WEIGHTS_PATH = 'cnn/yolov2_weights_oct.h5'
        self.LABELS = ['motorbike', 'three-wheeler', 'car', 'truck']
        self.W_NN_INPUT = 384
        self.H_NN_INPUT = 384
        self.OBJ_THRESHOLD = 0.2
        self.NMS_THRESHOLD = 0.3
        self.ANCHORS = [0.57273, 0.677385, 1.87446, 2.06253,
                        3.33843, 5.47434, 7.88282, 3.52778, 9.77052, 9.16828]

        '''
        CONFIG TRACKING
        '''
        self.TRACKING_FPS_APPROX = 24  # must be a multiple of detection_fps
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
        self.GHOST_BOX_DURATIONS_FRAMES = [sec * self.TRACKING_FPS_APPROX
                                           for sec in self.GHOST_BOX_DURATIONS_SECONDS]

        '''
        CONFIG MAPPING
        '''
        self.PIXELS_PER_METER = 100
        self.NUM_LAST_FRAMES_SPEED = 10
        self.COUNT_DIR_CHECK_POINT = [0.5, 7/8, 1]

        '''
        CONFIG GREEN TIME GENERATION
        '''
        self.PCUs = [0.6, 0.9, 1.1, 2.3]
        self.AVG_CYCLES = 1
        self.GREEN_MAX = 27
        self.GREEN_MIN = 7
        self.GREEN_DELTA = 50  # 20
        self.MIN_TOTAL_MEASURE = 5  # vehicles per minute

    @ property
    def LINE_THICKNESS(self):
        return max([self.H_SHOW/500, 1])
