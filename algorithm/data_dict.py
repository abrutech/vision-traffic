import copy
import numpy as np

class Data_Dict:
    def __init__(self,labels_sc,class_labels):
        self.sum_template= {
                s: {
                    c: {
                        'counts': np.zeros(len(class_labels),dtype=np.int),
                        'sum_speed_kmph': 0,
                        'sum_time_headway_s': 0,
                        'sum_space_headway_m': 0
                    } for c in counter_labels
            } for s, counter_labels in labels_sc.items()}

        self.avg_template = {
                s: {
                    c: {
                        'counts': [0]*len(class_labels),
                        'avg_speed_kmph': 0,
                        'avg_time_headway_s': 0,
                        'avg_space_headway_m': 0
                    } for c in counter_labels
            } for s, counter_labels in labels_sc.items()}

        self.reset()
    
    def reset(self):
        self.d = copy.deepcopy(self.sum_template)
        self._avg = copy.deepcopy(self.avg_template)

    def __iadd__(self, other):
        for s in self.d:
            for c in self.d[s]:
                for key in self.d[s][c]:
                    self.d[s][c][key] += other.d[s][c][key]
        return self

    @property
    def avg(self):
        for s in self.d:
            for c in self.d[s]:
                sum_count = np.sum(self.d[s][c]['counts'])
                if sum_count:
                    self._avg[s][c]['counts'] = self.d[s][c]['counts'].tolist()
                    self._avg[s][c]['avg_speed_kmph'] = round(self.d[s][c]['sum_speed_kmph'] / sum_count,1)
                    self._avg[s][c]['avg_time_headway_s'] = round(self.d[s][c]['sum_time_headway_s'] / sum_count,2)
                    self._avg[s][c]['avg_space_headway_m'] = round(self.d[s][c]['sum_space_headway_m'] / sum_count,2)
        return self._avg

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