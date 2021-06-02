import copy
import numpy as np

class Data_Dict:
    template = {}

    def __init__(self):
        self.d = copy.deepcopy(Data_Dict.template)

    def __iadd__(self, other):
        for s in self.d:
            for c in self.d[s]:
                for key in self.d[s][c]:
                    self.d[s][c][key] += other.d[s][c][key]
        return self

    @classmethod
    def set_template(cls,streamers,config):
        cls.template = {
                streamer.label: {
                    counter.label: {
                        'counts': np.zeros(len(config.LABELS),dtype=np.int),
                        'sum_speed_kmph': 0,
                        'sum_time_headway_s': 0,
                        'sum_space_headway_m': 0
                    } for counter in streamer.sensor.COUNTERS
            } for streamer in streamers}

    @property
    def avg(self):
        avg_dict = {}
        for s in self.d:
            avg_dict[s] = {}
            for c in self.d[s]:
                avg_dict[s][c] = {}

                sum_c = np.sum(self.d[s][c]['counts'])
                avg_dict[s][c]['counts'] = self.d[s][c]['counts'].tolist()

                for key in self.d[s][c]:
                    if key != 'counts':
                        if sum_c == 0:
                            avg_dict[s][c][key.replace('sum_', 'avg_')] = 0
                        else:
                            avg_dict[s][c][key.replace('sum_', 'avg_')] = self.d[s][c][key]/sum_c
        return avg_dict

    @property
    def zeroless(self):
        '''
        Print non zero values of all time count dictionary
        '''
        zeroless = {}
        for s in self.d:
            ds = {}
            for c in self.d[s]:
                dsc = {}
                for key in self.d[s][c]:
                    dsc['counts'] = self.d[s][c]['counts']
                    if key != 'counts':
                        if self.d[s][c][key] != 0:
                            dsc[key] = self.d[s][c][key]
                if dsc != {}:
                    ds[c] = dsc
            if ds != {}:
                zeroless[s] = ds
        return zeroless