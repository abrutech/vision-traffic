#!/usr/bin/env python
'''
Calculates green times using our delta algorithm, 
adjusts it iteratively to conform to minimum time & maximum time constraints.
Cycle time is approximately kept constant.
'''

from config import config

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Timer:
    def __init__(self, config):
        self.phase_greens_dynamic = list(
            config.PHASE_GREENS_STATIC)  # intially set to static

        self.sum_excess = 0

    def calculate_times(self, config):

        N = config.NUM_PHASES
        total_green = sum([phase.GREEN_STATIC for phase in config.PHASES])
        total_measure = sum([phase.smooth_measure for phase in config.PHASES])

        if not total_measure:
            self.phase_greens_dynamic = list(
                config.PHASE_GREENS_STATIC)
            return

        assert (N * config.GREEN_MIN) < total_green < (N * config.GREEN_MAX)

        for i, phase in enumerate(config.PHASES):
            phase.cycle_ratio = phase.smooth_measure / total_measure

            green = phase.GREEN_STATIC - \
                config.GREEN_DELTA/N + phase.cycle_ratio * config.GREEN_DELTA

            self.assign_green(i=i, green=round(green), config=config)

        for _ in range(50):
            for i in range(N):
                sum_valid = total_green - self.sum_excess
                if config.GREEN_MIN < self.phase_greens_dynamic[i] < config.GREEN_MAX:
                    excess = self.sum_excess * \
                        self.phase_greens_dynamic[i] / sum_valid
                    self.sum_excess -= excess
                    green = self.phase_greens_dynamic[i] + excess

                    self.assign_green(i=i, green=round(green), config=config)

            if abs(self.sum_excess) < 2:
                break
        self.sum_excess = 0

    def assign_green(self, i, green, config):
        if green > config.GREEN_MAX:
            self.sum_excess += config.GREEN_MAX - green
            self.phase_greens_dynamic[i] = config.GREEN_MAX

        elif green < config.GREEN_MIN:
            self.sum_excess += config.GREEN_MIN - green
            self.phase_greens_dynamic[i] = config.GREEN_MIN

        else:
            self.phase_greens_dynamic[i] = green


class TestSensor:
    def __init__(self):
        self.phase_measures = None


if __name__ == '__main__':
    ts = TestSensor()
    ts.phase_measures = [58, 0, 0, 0]

    tm = Timer(config)

    tm.calculate_times(config)
    print(tm.phase_greens_dynamic, sum(tm.phase_greens_dynamic))
