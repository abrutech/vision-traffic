'''
Creates a configuration object which is then imported and kept in all classes.
'''


__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

import numpy as np

class Config():
    '''
    Supposed to be set before starting. Not to be changed in the middle of the operation.
    '''

    def __init__(self):
        '''
        CONFIG OPERATION
        '''
        self.LOG_PATH = 'data/log/'

        '''
        AWS
        '''
        self.AWS_ACCESS_KEY_ID = "AKIASJAAQWS2GQQNXQH6"
        self.AWS_SECRET_ACCESS_KEY = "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"
        self.AWS_REGION = "ap-northeast-1"
        self.USER_UPLOAD_PATH = "data/video_input/user/"

        '''
        CONFIG VISUAL DEBUGGING
        '''
        self.WH_SHOW = np.array([1280,720])
        self.LINE_THICKNESS = int(max([self.WH_SHOW[1]/500, 2]))

        self.START_FRAME_I = 0
        self.SHOW_TRACKING = False
        self.SAVE_TRACKING_VIDEO = True
        self.SAVE_TRACKING_FRAMES = True
        self.SHOW_TRACK = True
        self.SHOW_BBOX_PREDICTED = False
        self.SHOW_DETECTIONS = False
        self.COLOR_BBOX_DETECTED =  (42,181,0)
        self.COLOR_BBOX_PREDICTED = (186,0,137)
        self.COLOR_BBOX_COUNTED =  (5,0,161)
        self.COLOR_TRACK =  (0,179,214)
        self.COLOR_TRACK_BROKEN = (20, 20, 20)

        self.COLOR_COUNT_LINE = (255,102,0)
        self.COLOR_EXIT_LINE = (0,0,204)
        self.COLOR_SPEED_LINE = (0,204,255)
        self.COLOR_COUNT_LINE_COUNTED = (255,204,51)
        self.COLOR_EXIT_LINE_COUNTED = (0,51,255)
        self.COLOR_SPEED_LINE_COUNTED = (0,255,255)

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
        self.CNN_DEVICE = 'cpu'
        self.CNN_WEIGHTS_CUDA_GDRIVE_ID = '1YLJWz_FneUfuK441E7thyF7fAKpkax9Q'
        self.CNN_WEIGHTS_CPU_GDRIVE_ID = '18rvPhT_WqcWiG7zc2bUkkHJff-ScXwEr'
        self.CNN_WEIGHTS_CPU_EIA_GDRIVE_ID = '1x8GkCbrp6YNR7MrlZkYtWfKh8F5wAtw-'
        self.CNN_WEIGHTS_CUDA_PATH ='./cnn/yolov5s_scripted_half.pt'
        self.CNN_WEIGHTS_CPU_PATH ='./cnn/yolov5s_scripted_cpu.pt'
        self.CNN_TEST_INPUT_DIR ='./cnn/test_data/input/'
        self.CNN_TEST_OUTPUT_DIR = './cnn/test_data/output/'
        self.CNN_W_IN = 640
        self.CNN_H_IN = 384
        self.CNN_CONF_THRES = 0.2
        self.CNN_IOU_THRES = 0.4
        self.CNN_AGNOSTIC_NMS = True
        self.CNN_STRIDE = 32
        self.LABELS = ['MCL', 'TWL', 'CAR', 'VAN', 'MBU', 'LBU', 'LGV', 'MG1', 'MG2', 'HG3', 'AG3', 'AG4', 'AG5', 'AG6', 'FVH', 'PER', 'BCL', 'TRN']

        '''
        CONFIG TRACKING
        '''
        self.UNTRACKED_CLASSES = [15]
        self.TRACKING_FPS_APPROX = 24 # must be a multiple of detection_fps
        self.START_TRACK_OFFSET = 1/20
        self.IOU_TRACKING_THRESHOLD = self.CNN_CONF_THRES
        self.START_TRACK_THRESHOLD = 0.3
        self.MOVE_RATIO_THRESHOLD = 0.005
        self.REMOVE_AFTER_FRAMES = 3
        self.MISSED_BBOX_ENLARGE_FACTOR = 1.5
        self.SPEED_FACTOR_X = 1
        self.SPEED_FACTOR_Y = 1.5
        self.TRACKING_REIGION = np.array([[0,0],[1,1]])
        self.TRACK_ALPHA = 0.01 # smaller the smoother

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

        '''
        CONFIG OUT BOOK
        '''
        self.SHEETS_FOLDER_ID = '1kNwsLTlujtjTQpXpLu_vnW0O29LbE9un'
        self.SHEETS_CREDS_PATH = "data/config/google_sheets.json"
        self.VEHICLE_ROW_BUFFER = 2

        '''
        CONFIG EMAIL
        '''
        self.EMAIL_ID = "abrutech.drive@gmail.com"
        self.PASSWORD = "@bRuTeCh"
        self.AUTH_EMAILS_PATH = "data/config/auth_emails.json"