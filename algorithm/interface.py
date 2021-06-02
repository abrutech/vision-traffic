import copy

def get_avg_dict(sum_dict):
    avg_dict = {}
    for s in sum_dict:
        avg_dict[s] = {}
        for c in sum_dict[s]:
            avg_dict[s][c] = {}

            avg_dict[s][c]['counts'] = copy.deepcopy(sum_dict[s][c]['counts'])
            sum_c = sum(sum_dict[s][c]['counts'].values())

            if sum_c != 0:
                for key in sum_dict[s][c]:
                    if key != 'counts':
                        avg_dict[s][c][key.replace('sum_', 'avg_')] = sum_dict[s][c][key]/sum_c
    return avg_dict

def remove_zeros_dict(in_dict):
    '''
    Print non zero values of all time count dictionary
    '''
    print_dict = {}
    for s in in_dict:
        ds = {}
        for c in in_dict[s]:
            dsc = {}
            for key in in_dict[s][c]:
                if key == 'counts':
                    dsck_counts = {}
                    for v in in_dict[s][c][key]:
                        if in_dict[s][c][key][v] != 0:
                            dsck_counts[v] = in_dict[s][c][key][v]
                    if dsck_counts != {}:
                        dsc['counts'] = dsck_counts
                else:
                    if in_dict[s][c][key] != 0:
                        dsc[key] = in_dict[s][c][key]
            if dsc != {}:
                ds[c] = dsc
        if ds != {}:
            print_dict[s] = ds
    return print_dict