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
    def __init__(self, LANE_GROUPS, GREEN_STATIC, config):
        self.LANE_GROUPS = LANE_GROUPS
        self.GREEN_STATIC = GREEN_STATIC
        self.cycle_critical_pcu = 0
        self.cycle_measure = 0
        self.cycle_ratio = 0
        self.smooth_measure = 0
        self.green_dynamic = GREEN_STATIC
        self.config = config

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

    def get_smooth_measure(self):
        self.config.num_cycles += 1
        '''
        Moving average across cycles
        '''
        self.smooth_measure += (self.cycle_measure - self.smooth_measure) / \
            min(self.config.num_cycles, self.config.AVG_CYCLES)
