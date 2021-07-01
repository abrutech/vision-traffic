import numpy as np

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2021"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

class Counter:
    def __init__(self, counter_dict, config, group_label=None):

        self.type_counts = [0] * len(config.LABELS)
        self.prev_vehicle_label_text = ''
        self.prev_vehicle_frame_i = 0

        self.group_label = group_label # timing
        self.config = config

        self.label = counter_dict['label']
        self.update(counter_dict)

        self.frames_after_count = 0

    def update(self, counter_dict):
        '''
        Parse JSON as packed by react frontend
        '''
        self.is_speed = counter_dict['is_speed']

        self.count_line = np.array([
            counter_dict['count_line_p1'], 
            counter_dict['count_line_p2']])
        self.exit_line = np.array([
            counter_dict['exit_line_p1'], 
            counter_dict['exit_line_p2']])

        if self.is_speed:
            self.speed_line = np.array([
                counter_dict['speed_line_p1'], 
                counter_dict['speed_line_p2']])
            self.speed_distance = counter_dict['speed_distance']
        else:
            self.speed_line = np.zeros((2,2))
            self.speed_distance = None

    @staticmethod
    def pack_lines(counters):
        '''
        lines.shape = (counters, count-exit-speed:3, points:2, coords:2)
        '''
        return np.array([[c.count_line, c.exit_line, c.speed_line] for c in counters])

    @property
    def count(self):
        return sum(self.type_counts)

    @property
    def pcu_count(self):
        return sum([count * pcu
                    for count, pcu in zip(self.type_counts, self.config.PCUs)])

    def reset_counts(self):
        self.type_counts = [0] * len(self.config.LABELS)

def check_oriented_intersection(lines_1, lines_2):
    '''
    Checks if two sets of lines intersect in specific orientation

    lines_x.shape = (..., p1p2 :2, xy :2)
    return.shape  = (...)

    Returns true if intersection orientation of (b,c) is as follows:

    c2:(0,1) b1:(1,1)
            X
    b2:(0,0) c1:(1,0)

    This is true, only if the traversal (c1-b1-c2-b2) forms a convex and counterclockwise polygon

    Mathematically:
        - 2D cross-products of consecutive edge-vectors (counterclockwise) are all positive.
        - If any 2D cross-product is negative, that vector is oriented clockwise relative to previous vector, hence polygon not concave

        counterclockwise edges: (b1-c1) , (c2-b1) , (b2-c2) , (c1-b2)

        1. (b1-c1) x (c2-b1) > 0
        2. (c2-b1) x (b2-c2) > 0
        3. (b2-c2) x (c1-b2) > 0
        4. (c1-b2) x (b1-c1) > 0

    Implementation:
        diff_1 =    (b1-c1)     : b-c
                    (b2-c2)

        diff_2 =    (c2-b1)     : c.roll()-b
                    (c1-b2)
        
        diff_1_r =  (b1-c1)     : diff_1.tile()
                    (b2-c2)
                    (b1-c1)
                    (b2-c2)

        diff_2_r =  (c2-b1)     : diff_2.repeat()
                    (c2-b1)
                    (c1-b2)
                    (c1-b2)
        
        cross =     (b1-c1) x (c2-b1) > 0    (1)
                    (b2-c2) x (c2-b1) < 0   -(2)
                    (b1-c1) x (c1-b2) < 0   -(4)
                    (b2-c2) x (c1-b2) > 0    (3)
        
        sign(cross) == [1,-1,-1,1]
    '''

    diff_1 = lines_1-lines_2
    diff_2 = np.roll(lines_2,1,axis=-2)-lines_1

    diff_1_r = np.tile(diff_1,[2,1])
    diff_2_r = np.repeat(diff_2,repeats=2,axis=-2)

    cross = np.cross(diff_1_r,diff_2_r,axis=-1)

    return np.all(np.sign(cross)==[1,-1,-1,1], axis=-1)

def _test_check_oriented_intersect(N1,N2):
    def _get_line(points):
        p1 = np.ones(3)
        p2 = np.ones(3)

        p1[:2] = points[0]
        p2[:2] = points[1]

        return np.cross(p1,p2)
        
    def _brute_check_oriented_intersect(lb,lc):
        b_line = _get_line(lb)
        c_line = _get_line(lc)

        p_meet = np.cross(b_line,c_line)
        p_meet /= p_meet[2]

        '''
        Check range
        '''
        xmin = max(min(lb[:,0]),min(lc[:,0]))
        ymin = max(min(lb[:,1]),min(lc[:,1]))
        p_min = np.array([xmin,ymin])

        xmax = min(max(lb[:,0]),max(lc[:,0]))
        ymax = min(max(lb[:,1]),max(lc[:,1]))
        p_max = np.array([xmax,ymax])

        is_intersect = np.all(p_meet[:2] >= p_min) and np.all(p_meet[:2] <= p_max)

        '''
        Check orientation
        '''
        is_oriented = np.cross(lc[1]-lc[0], lb[1]-lb[0]) > 0

        oriented_intersect = is_intersect and is_oriented

        # print((xmin,ymin),(xmax,ymax))
        # print(is_intersect)
        # print(is_oriented)

        return oriented_intersect

    '''
    Randomized Testing
    '''
    for _ in range(100):
        b = np.random.randn(2,2)*100
        c = np.random.randn(N1,N2,2,2)*100

        result = check_oriented_intersection(b,c)

        for i_1 in range(N1):
            for i_2 in range(N2):
                brute_result = _brute_check_oriented_intersect(b,c[i_1,i_2])

                print(result[i_1,i_2]==brute_result)

if __name__ == '__main__':
  _test_check_oriented_intersect(5,3)