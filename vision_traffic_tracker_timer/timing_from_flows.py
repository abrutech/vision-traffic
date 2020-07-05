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
    text = 'Flow: '
    num_vals_expected = 0
    for way_n in config.LANES.keys():
        for lane_n in config.LANES[way_n].keys():
            text += way_n + lane_n + ', '
            num_vals_expected += 1
        text += '-'

    print(text)

    while True:
        flow = input('Flow: ')
        flow = flow.replace(' ', '').replace('-', '')
        flow = flow.split(',')
        flow = [float(f) for f in flow]

        if len(flow) != num_vals_expected:
            print('12 values not given')
            continue

        i = 0
        for way_n in config.LANES.keys():
            for lane_n in config.LANES[way_n].keys():
                config.LANES[way_n][lane_n].cycle_measure = flow[i]
                i += 1
        sensor.after_cycle(config=config)
        timing_maker.calculate_times(config=config)
        print('timings: ', [phase.green_dynamic for phase in config.PHASES])

        pass


if __name__ == '__main__':
    timing_from_flows(config=config)
