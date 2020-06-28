#!/usr/bin/env python
'''
Given a list of lane flows (as a terminal input), prints timing
'''

from timer.delta_timer import Timer
from sensor.weighted_flow_sensor import Weighted_Flow_Sensor
from config import config

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


def timing_from_flows(config):
    sensor = Weighted_Flow_Sensor(cnn=None,
                                  tracker=None,
                                  config=config
                                  )
    timing_maker = Timer(config)

    print('Enter flow in each lane in the format:')
    print('Flow: nl, nc, nr - el, ec, er - sl, sc, sr - wl, wc, wr')

    while True:
        flow = input('Flow: ')
        flow = flow.replace(' ', '').replace('-', ',')
        flow = flow.split(',')
        flow = [float(f) for f in flow]

        if len(flow) != 12:
            print('12 values not given')
            continue

        i = 0
        for way_n in ('n', 'e', 's', 'w'):
            for lane_n in ('l', 'c', 'r'):
                config.TRAFFIC[way_n][lane_n].cycle_measure = flow[i]
                i += 1
        sensor.after_cycle(config=config)
        timing_maker.calculate_times(config=config,
                                     sensor=sensor)
        print('phase measures: ', sensor.phase_measures)
        print('timings: ', timing_maker.phase_greens_dynamic)

        pass


if __name__ == '__main__':
    timing_from_flows(config=config)
