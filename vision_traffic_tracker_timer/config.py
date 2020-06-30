'''
Creates a configuration object which is then imported and passed to all functions.
Config object can be modified by the user (manually or via GUI)
'''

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
        self.DEBUG = True
        self.PRINT_DEBUG_LOG = True
        self.SAVE_TRACKING_VIDEO = False
        self.SAVE_TRACKING_FRAMES = False

        self.SHOW_TRACK = True
        self.SHOW_BBOX = True
        self.SHOW_BBOX_PREV = True
        self.SHOW_BBOX_PREDICTED = True
        self.SHOW_BBOX_LEAVING = True
        self.SHOW_REGIONS = True
        self.SHOW_LANES = True

        self.DIRECTORY_PATH = 'data/video_input/'
        self.LOG_PATH = 'data/log/'
        self.FILENAMES = ['n.MOV']
        self.PROCESSING_FPS = 10
        self.H_SHOW = 480
        self.W_SHOW = 853

        self.COLOR_LANES = (0, 255, 0)
        self.COLOR_REGIONS = (0, 0, 255)
        self.COLOR_BBOX = (0, 255, 0)
        self.COLOR_BBOX_LAST = (255, 0, 255)
        self.COLOR_BBOX_PREDICTED = (0, 0, 255)
        self.COLOR_BBOX_COUNTED = (255, 0, 0)
        self.COLOR_TRACK = (0, 255, 255)
        self.COLOR_TRACK_BROKEN = (0, 0, 0)
        self.LINE_THICKNESS = 1

        self.Y_MIN_RATIO = 1/3
        self.Y_MAX_START_RATIO = 12/16
        self.X_MAX_START_RATIO = 14/16
        self.Y_MAX_END_RATIO = 31/32
        self.X_MAX_END_RATIO = 31/32
        self.IOU_TRACKING_THRESHOLD = 0.2
        self.START_TRACK_THRESHOLD = 0.3
        self.REMOVE_AFTER_FRAMES = 5
        self.MISSED_BBOX_ENLARGE_FACTOR = 1.5
        self.SPEED_FACTOR = 1.5
        self.SPEED_FACTOR_X = 1
        self.SPEED_FACTOR_Y = 1.5

        self.PCU = [1, 1, 1, 1]
        self.AVG_CYCLES = 1
        self.NUM_PHASES = 4
        self.PHASE_GREENS_STATIC = (17, 12, 17, 7)
        self.GREEN_MAX = 27
        self.GREEN_MIN = 7
        self.GREEN_DELTA = 50  # 20
        self.MIN_TOTAL_MEASURE = 5  # vehicles per minute

        self.WEIGHTS_PATH = 'cnn/yolov2_weights_oct.h5'
        self.LABELS = ['motorbike', 'three-wheeler', 'car', 'truck']
        self.W_NN_INPUT = 384
        self.H_NN_INPUT = 384
        self.OBJ_THRESHOLD = 0.3
        self.NMS_THRESHOLD = 0.3
        self.ANCHORS = [0.57273, 0.677385, 1.87446, 2.06253,
                        3.33843, 5.47434, 7.88282, 3.52778, 9.77052, 9.16828]

        self.TRAFFIC = {
            'n': {
                'r': Lane(name='r',
                          phase=0,
                          adjustment=1,
                          x_limits=(11/384, 121/384),
                          line_limits=(Line((11, 383), (160, 0)),
                                       Line((121, 383), (168, 0))
                                       )),
                'c': Lane(name='c',
                          phase=0,
                          adjustment=1,
                          x_limits=(121/384, 297/384),
                          line_limits=(Line((121, 383), (160, 0)),
                                       Line((383, 297), (168, 0))
                                       )),
                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(297/384, 383/384),
                          line_limits=(Line((297, 383), (160, 0)),
                                       Line((383, 226), (168, 0))
                                       ))
            },
            'e': {
                'r': Lane(name='r',
                          phase=3,
                          adjustment=1,
                          x_limits=(69/384, 167/384),
                          line_limits=(Line((64, 383), (154, 0)),
                                       Line((167, 383), (154, 0))
                                       )),
                'c': Lane(name='c',
                          phase=2,
                          adjustment=1,
                          x_limits=(167/384, 291/384),
                          line_limits=(Line((167, 383), (154, 0)),
                                       Line((291, 383), (164, 0))
                                       )),
                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(291/384, 383/384),
                          line_limits=(Line((291, 383), (154, 0)),
                                       Line((383, 315), (164, 0))
                                       ))
            },
            's': {
                'r': Lane(name='r',
                          phase=1,
                          adjustment=1,
                          x_limits=(58/384, 150/384),
                          line_limits=(Line((58, 383), (187, 0)),
                                       Line((150, 383), (187, 0))
                                       )),
                'c': Lane(name='c',
                          phase=1,
                          adjustment=1,
                          x_limits=(150/384, 338/384),
                          line_limits=(Line((150, 383), (187, 0)),
                                       Line((338, 383), (187, 0))
                                       )),
                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(338/384, 383/384),
                          line_limits=(Line((333, 383), (187, 0)),
                                       Line((383, 220), (187, 0))
                                       ))
            },
            'w': {
                'r': Lane(name='r',
                          phase=3,
                          adjustment=1,
                          x_limits=(83/384, 176/384),
                          line_limits=(Line((83, 383), (187, 0)),
                                       Line((176, 383), (187, 0))
                                       )),
                'c': Lane(name='c',
                          phase=2,
                          adjustment=1,
                          x_limits=(176/384, 268/384),
                          line_limits=(Line((176, 383), (187, 0)),
                                       Line((268, 383), (187, 0))
                                       )),
                'l': Lane(name='l',
                          phase=-1,
                          adjustment=1,
                          x_limits=(268/384, 383/384),
                          line_limits=(Line((268, 383), (187, 0)),
                                       Line((383, 324), (187, 0))
                                       ))
            }
        }

        self.set_param()

    def set_param(self):
        self.GREEN_TOTAL = sum(self.PHASE_GREENS_STATIC)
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

    def __init__(self, name, phase, adjustment=1, x_limits=None, line_limits=None):
        self.name = name
        self.phase = phase
        self.adjustment = adjustment
        self.x_limits = min(x_limits), max(x_limits)
        self.line_limits = line_limits
        self.measure = self.cycle_measure = 0

    def is_leaving_via(self, xmax, x_center, config):
        if self.name == 'l':
            if xmax > config.X_MAX_END_RATIO:
                # print('lane', 'l')
                return True
        else:
            if self.x_limits[0] <= x_center <= self.x_limits[1]:
                return True
                # print('lane', lane.name)


# --------------------------------------------------------
config = Config()
