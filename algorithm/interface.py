import copy

class Data_Dict:
    template = {}

    def __init__(self):
        self.d = copy.deepcopy(Data_Dict.template)

    @classmethod
    def set_template(cls,streamers,config):
        cls.template = {
                streamer.label: {
                    counter.label: {
                        'counts': {vehicle_label: 0 for vehicle_label in config.LABELS},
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

                avg_dict[s][c]['counts'] = copy.deepcopy(self.d[s][c]['counts'])
                sum_c = sum(self.d[s][c]['counts'].values())

                if sum_c != 0:
                    for key in self.d[s][c]:
                        if key != 'counts':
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
                    if key == 'counts':
                        dsck_counts = {}
                        for v in self.d[s][c][key]:
                            if self.d[s][c][key][v] != 0:
                                dsck_counts[v] = self.d[s][c][key][v]
                        if dsck_counts != {}:
                            dsc['counts'] = dsck_counts
                    else:
                        if self.d[s][c][key] != 0:
                            dsc[key] = self.d[s][c][key]
                if dsc != {}:
                    ds[c] = dsc
            if ds != {}:
                zeroless[s] = ds
        return zeroless