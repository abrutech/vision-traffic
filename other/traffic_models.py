'''
Classes that model the traffic
'''

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Lane:
    def __init__(self,
                 label,
                 line_points=[(), ()],
                 type_counts=[0],
                 PCUs=[1],
                 group_label=None):
        '''
        Sensing
        '''
        self.label = label
        self.line_points = line_points
        self.type_counts = type_counts
        self.prev_vehicle_label_text = ''
        self.prev_vehicle_timestamp_s = 0

        '''
        Timing
        '''
        self.group_label = group_label
        self.TYPE_COUNTS_DEFAULT = type_counts
        self.PCUs = PCUs

    @property
    def count(self):
        return sum(self.type_counts)

    @property
    def pcu_count(self):
        return sum([count * pcu
                    for count, pcu in zip(self.type_counts, self.PCUs)])

    def reset_counts(self):
        self.type_counts = self.TYPE_COUNTS_DEFAULT


class Lane_Group:
    def __init__(self, label, LANES, FACTORS=None):
        self.label = label
        self.LANES = LANES
        self.FACTORS = FACTORS if FACTORS else [1]*len(LANES)

        assert len(LANES) == len(self.FACTORS)

    @property
    def cycle_measure(self):
        '''
        Eg:
        Flow of a lane group = "u1 + u2 + 0.5 * r"
        u1, u2, r are already weighted by the lane adjustments
        '''

        return sum([lane.pcu_count * factor
                    for lane, factor
                    in zip(self.LANES, self.FACTORS)])

    def reset_counts(self):
        for lane in self.LANES:
            lane.reset_counts()


class Phase:
    def __init__(self, label, LANE_GROUPS, GREEN_STATIC, AVG_CYCLES):
        self.label = label
        self.LANE_GROUPS = LANE_GROUPS
        self.GREEN_STATIC = GREEN_STATIC
        self.AVG_CYCLES = AVG_CYCLES
        self.green_dynamic = GREEN_STATIC
        self.smooth_measure = 0

    @property
    def measure(self):
        '''
        Critical flow is max flow among cycles
        '''
        # Get PCU weighted critical count
        self.cycle_critical_pcu = max([group.cycle_measure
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
        return self.cycle_critical_pcu / self.green_dynamic

    def get_smooth_measure(self, num_cycles):
        '''
        Moving average across cycles
        '''
        self.smooth_measure += (self.measure - self.smooth_measure) / \
            min(num_cycles, self.AVG_CYCLES)

        return self.smooth_measure

    def reset_counts(self):
        for group in self.LANE_GROUPS:
            group.reset_counts()
