#!/usr/bin/env python
'''
Calculates green times using our delta algorithm,
adjusts it iteratively to conform to minimum time & maximum time constraints.

* Cycle time is approximately kept constant.
* Works on top of static timing
* dynamic_i = static_i - cycle_time / N + critical_flow_ratio * delta_T
'''

if __package__ == 'timer':
    from other.traffic_models import Lane, Lane_Group, Phase
else:
    import os
    import sys
    os.chdir('..')
    sys.path.append("./")
    from other.traffic_models import Lane, Lane_Group, Phase

import logging
import sys

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Delta_Timer:
    def __init__(self, PARAM_DICT, LANES=[]):
        '''
        * Assign lane_group labels to Lane objects
        * Get a unique set of lane group labels
        '''
        LANE_GROUP_LABELS = []
        if not LANES:
            for stream_d in PARAM_DICT['streams']:
                for lane_d in stream_d['lanes']:
                    group_label = lane_d['lane_group']
                    if not group_label == '':
                        LANES += [Lane(label=lane_d['label'],
                                       group_label=group_label)]
                        LANE_GROUP_LABELS += [group_label]
        else:
            for lane in LANES:
                for stream_d in PARAM_DICT['streams']:
                    for lane_d in stream_d['lanes']:
                        group_label = lane_d['lane_group']
                        if not group_label == '':
                            LANE_GROUP_LABELS += [group_label]
                            lane.group_label = group_label

        LANE_GROUP_LABELS = set(LANE_GROUP_LABELS)  # Get only unique values

        phase_lane_groups = set([label
                                 for phase_d in PARAM_DICT['timing_params']['phases']
                                 for label in phase_d['lane_groups']])
        if LANE_GROUP_LABELS != phase_lane_groups:
            logging.critical("Unique lane groups dont match. \n" +
                             f"Phase lane_groups: {phase_lane_groups}\n" +
                             f"lane lane_groups: {LANE_GROUP_LABELS}")
            sys.exit()

        '''
        Create Lane groups & assign lanes
        '''
        LANE_GROUPS = []
        for label in LANE_GROUP_LABELS:
            lanes = [lane for lane in LANES if lane.group_label == label]
            LANE_GROUPS += [Lane_Group(label=label, LANES=lanes)]

        '''
        Create phases
        '''
        self.PHASES = []
        for phase_d in PARAM_DICT['timing_params']['phases']:
            self.PHASES += [Phase(label=phase_d['label'],
                                  LANE_GROUPS=[group
                                               for group in LANE_GROUPS
                                               if group.label in phase_d['lane_groups']],
                                  GREEN_STATIC=phase_d['static_green'],
                                  AVG_CYCLES=PARAM_DICT['timing_params']['avg_cycles'])
                            ]

        self.GREEN_MAX = PARAM_DICT['timing_params']['green_max']
        self.GREEN_MIN = PARAM_DICT['timing_params']['green_min']
        self.GREEN_DELTA = PARAM_DICT['timing_params']['green_delta']
        self.MIN_CRITICAL_PCU_FLOW = PARAM_DICT['timing_params']['min_critical_pcu_flow']

        self.sum_excess = 0
        self.num_cycles = 0

    @property
    def cycle_time(self):
        sum([phase.green_dynamic for phase in self.PHASES])

    def calculate_times(self):

        N = len(self.PHASES)
        total_green = sum([phase.GREEN_STATIC for phase in self.PHASES])
        total_measure = sum([phase.get_smooth_measure(self.num_cycles)
                             for phase in self.PHASES])

        '''
        If total critical pcu is too small, revert to static timing
        '''
        if total_measure < self.MIN_CRITICAL_PCU_FLOW:
            for phase in self.PHASES:
                phase.green_dynamic = phase.GREEN_STATIC
            return

        '''
        Apply delta algorithm
        '''
        for phase in self.PHASES:
            phase.cycle_ratio = phase.smooth_measure / total_measure

            green = phase.GREEN_STATIC - self.GREEN_DELTA / N + \
                phase.cycle_ratio * self.GREEN_DELTA

            self.assign_green(phase=phase, green=round(green))

        '''
        Ensure max, min green time constraints
        '''
        for _ in range(50):
            for phase in self.PHASES:
                sum_valid = total_green - self.sum_excess
                if self.GREEN_MIN < phase.green_dynamic < self.GREEN_MAX:
                    excess = self.sum_excess * phase.green_dynamic / sum_valid
                    self.sum_excess -= excess
                    green = phase.green_dynamic + excess

                    self.assign_green(phase=phase,
                                      green=round(green))

            if abs(self.sum_excess) < 2:
                break

        self.sum_excess = 0

    def assign_green(self, phase, green):
        if green > self.GREEN_MAX:
            self.sum_excess += self.GREEN_MAX - green
            phase.green_dynamic = self.GREEN_MAX

        elif green < self.GREEN_MIN:
            self.sum_excess += self.GREEN_MIN - green
            phase.green_dynamic = self.GREEN_MIN

        else:
            phase.green_dynamic = green

    def reset_counts(self):
        for phase in self.PHASES:
            phase.reset_counts()


if __name__ == '__main__':
    '''
    Given configuration and PCU counts for each lane at every cycle, get timings manually
    '''

    PARAM_DICT = {
        'timing_params': {'avg_cycles': 1,
                          'green_max': 27,
                          'green_min': 7,
                          'green_delta': 50,
                          'min_critical_pcu_flow': 4,
                          'phases': [
                              {'label': '1',
                               'lane_groups': ['su', 'sr'],
                               'static_green': 17
                               },
                              {'label': '2',
                               'lane_groups': ['nu', 'nr'],
                               'static_green': 12
                               },
                              {'label': '3',
                               'lane_groups': ['wu', 'eu'],
                               'static_green': 17
                               },
                              {'label': '4',
                               'lane_groups': ['wr', 'er'],
                               'static_green': 7
                               }
                          ]
                          },
        'streams': [
            {'lanes': [{'label': 'r',
                        'lane_group': 'nr',
                        },
                       {'label': 'u',
                        'lane_group': 'nu',
                        },
                       {'label': 'l',
                        'lane_group': '',
                        }
                       ]
             },
            {'lanes': [{'label': 'r',
                        'lane_group': 'er',
                        },
                       {'label': 'u',
                        'lane_group': 'eu',
                        }
                       ]
             },
            {'lanes': [{'label': 'r',
                        'lane_group': 'sr',
                        },
                       {'label': 'u',
                        'lane_group': 'su',
                        },
                       {'label': 'l',
                        'lane_group': '',
                        }
                       ]
             },
            {'lanes': [{'label': 'r',
                        'lane_group': 'wr',
                        },
                       {'label': 'l',
                        'lane_group': 'wu',
                        }
                       ]
             }
        ],
    }

    timer = Delta_Timer(PARAM_DICT=PARAM_DICT)

    '''
    For cycle
    '''
    while True:
        timer.num_cycles += 1

        print('\nCycle time: ', sum([p.GREEN_STATIC for p in timer.PHASES]))
        print('Static phase timings: ', [p.GREEN_STATIC for p in timer.PHASES])

        print("Enter PCU counts during the last cycle for:\n")

        for phase in timer.PHASES:
            for group in phase.LANE_GROUPS:
                for lane in group.LANES:
                    lane.type_counts = [float(input(
                        f"Phase-{phase.label}, Group-{group.label}, lane-{lane.label}: "))]

        timer.calculate_times()
        timer.reset_counts()

        print('Dynamic phase timings: ',
              [p.green_dynamic for p in timer.PHASES])
