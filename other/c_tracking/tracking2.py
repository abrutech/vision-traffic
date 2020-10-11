import numpy as np
import cv2
from matplotlib import pyplot as plt
from copy import deepcopy
from c_algo import Track, get_iou, get_interval_overlap
import pickle
from glob import glob

from Class_Modified_YoloV2 import YOLOv2_Modified

tracks = []
tracks_all = []

new_id = 0

TRACKING_START_THRESHOLD = 0.3
IOU_TRACKING_THRESHOLD = 0.2
WAY_IOA_THRESHOLD = 0.7
REMOVE_BROKEN_TRACKS_AFTER_FRAMES = 3

class Way():
    def __init__(self, xmin, ymin, xmax, ymax):
        self.xmin=xmin
        self.ymin=ymin
        self.xmax=xmax
        self.ymax=ymax

way_config = [Way(0,0,0.5,0.5), Way(0.5,0,1,0.5), Way(0,0.5,0.5,1), Way(0.5,0.5,1,1)]
    
Y_MAX_START_RATIO = 12/16
X_MAX_START_RATIO = 12/16
Y_MIN_START_RATIO = 0.01 #1/8
Y_MAX_END_RATIO = 14/16
X_MAX_END_RATIO = 14/16

phase_counts = [0,0,0,0]

class Lane():
    def __init__(self, phase, x_limits, weight):
        self.phase = phase
        self.x_limits = x_limits
        self.weight = weight
        
traffic_config = [
    [Lane(0, (0.34, 0.58), 1),Lane(0, (0.58, 0.788), 1),Lane(-1, (0.788, 1), 1)],
    [Lane(3, (0.0, 0.251), 1),Lane(2, (0.251, 0.472), 1),Lane(-1, (0.472, 1), 1)],
    [Lane(1, (0.076, 0.354), 1),Lane(1, (0.354, 0.592), 1),Lane(-1, (0.592, 1), 1)],
    [Lane(3, (0.239, 0.484), 1),Lane(2, (0.484, 0.743), 1),Lane(-1, (0.743, 1), 1)],
]

LABELS = ['motorbike/bicycle', 'three-wheeler', 'car/van', 'truck']
pcu_config = (1,1,1,1)
CLASSES = 4



def track_vehicles(bboxes):
    global tracks, new_id, phase_counts
    
    bboxes = deepcopy(bboxes)

    '''
    Association
    '''
    for track in tracks:

        if track.counted:
            tracks.remove(track)

        bbox_best = None
        bbox_best_iou = IOU_TRACKING_THRESHOLD

        for bbox in bboxes:
            ''' Check way overlap and delete bbox'''
            ioa_best = WAY_IOA_THRESHOLD
            way_best = -1
            for way_i in range(4):
                intersect_w = get_interval_overlap(
                    bbox.xmin, bbox.xmax, way_config[way_i].xmin, way_config[way_i].xmax)
                intersect_h = get_interval_overlap(
                    bbox.ymin, bbox.ymax, way_config[way_i].ymin, way_config[way_i].ymax)

                intersect = intersect_w * intersect_h

                w1, h1 = bbox.xmax-bbox.xmin, bbox.ymax-bbox.ymin
                area = w1 * h1
                ioa = intersect / area

                if ioa_best < ioa:
                    ioa_best = ioa
                    way_best = way_i

            if way_best == -1:
                bboxes.remove(bbox)
                continue


            '''Vehicle hasnt entered'''
            ymax_norm = (bbox.ymax - way_config[way_best].ymin)*2
            if ymax_norm < Y_MIN_START_RATIO:
                bboxes.remove(bbox)
                continue

            iou = get_iou(bbox, track)

            if iou > bbox_best_iou:
                bbox_best_iou = iou
                bbox_best = bbox

        '''No match found'''
        if bbox_best is None:
            if track.miss > REMOVE_BROKEN_TRACKS_AFTER_FRAMES:
                tracks.remove(track)
            else: 
                track.miss += 1

            continue


        '''Match found'''
        bbox_x = (bbox_best.xmin + bbox_best.xmax)/2
        bbox_y = (bbox_best.ymin + bbox_best.ymax)/2
        track_x = (track.xmin_upd + track.xmax_upd)/2 - track.delta_x
        track_y = (track.ymin_upd + track.ymax_upd)/2 - track.delta_y
        delta_x = bbox_x - track_x
        delta_y = bbox_y - track_y

        track.xmin_upd = bbox_best.xmin + delta_x
        track.xmax_upd = bbox_best.xmax + delta_x
        track.ymin_upd = bbox_best.ymin + delta_y
        track.ymax_upd = bbox_best.ymax + delta_y

        track.delta_x  = delta_x
        track.delta_y  = delta_y
        track.counted = 0
        track.num_frames += 1
        track.miss = 0
        track.label = bbox_best.label
        track.score = bbox_best.score
        track.sum_scores[bbox_best.label] += bbox_best.score

        ''' If vehicle left '''
        xmin_norm = (bbox_best.xmin - way_config[track.way].xmin)*2
        xmax_norm = (bbox_best.xmax - way_config[track.way].xmin)*2
        ymin_norm = (bbox_best.ymin - way_config[track.way].ymin)*2
        ymax_norm = (bbox_best.ymax - way_config[track.way].ymin)*2

        vehicle_left = ymax_norm > Y_MAX_END_RATIO or xmax_norm > X_MAX_END_RATIO
        if vehicle_left:
            track.counted = 1

            # Finalize label & score
            max_sum_score = -1
            total_scores = 0

            for label_i in range(CLASSES):
                sum_score = track.sum_scores[label_i]
                total_scores += sum_score
                if max_sum_score < sum_score:
                    max_sum_score = sum_score
                    track.label = label_i

            track.score = track.sum_scores[track.label]/total_scores

            # find the best match lane
            x_norm = (xmin_norm + xmax_norm)/2

            for lane_i in range(3):
                lane = traffic_config[track.way][lane_i]
                if lane.x_limits[0] < x_norm and x_norm < lane.x_limits[1]:
                    phase_counts[traffic_config[track.way][lane_i].phase] += pcu_config[track.label] * lane.weight

            # print("vehicle left ", track.id, LABELS[track.label], track.score, track.way, track.sum_scores)

        bboxes.remove(bbox_best)


    '''
    Add New Tracks
    '''
    for bbox in bboxes:

        '''Deciding way'''
        ioa_best = WAY_IOA_THRESHOLD
        way_best = -1
        for way_i in range(4):
            intersect_w = get_interval_overlap(
                bbox.xmin, bbox.xmax, way_config[way_i].xmin, way_config[way_i].xmax)
            intersect_h = get_interval_overlap(
                bbox.ymin, bbox.ymax, way_config[way_i].ymin, way_config[way_i].ymax)

            intersect = intersect_w * intersect_h

            w1, h1 = bbox.xmax-bbox.xmin, bbox.ymax-bbox.ymin
            area = w1 * h1
            ioa = intersect / area

            if ioa_best < ioa:
                ioa_best = ioa
                way_best = way_i

        if ioa_best == -1:
            bboxes.remove(bbox)
            continue      

        xmin_norm = (bbox.xmin - way_config[way_best].xmin)*2
        xmax_norm = (bbox.xmax - way_config[way_best].xmin)*2
        ymin_norm = (bbox.ymin - way_config[way_best].ymin)*2
        ymax_norm = (bbox.ymax - way_config[way_best].ymin)*2

        to_start = (bbox.score > TRACKING_START_THRESHOLD) and (ymin_norm > Y_MIN_START_RATIO) and (xmax_norm < X_MAX_START_RATIO) and (ymax_norm < Y_MAX_START_RATIO)
        if to_start:
            track = Track()

            track.way = way_best

            h = bbox.ymax - bbox.ymin
            delta_x = 0
            delta_y = h/2

            track.xmin_upd = bbox.xmin
            track.xmax_upd = bbox.xmax
            track.ymin_upd = bbox.ymin + delta_y
            track.ymax_upd = bbox.ymax + delta_y

            track.delta_x  = delta_x
            track.delta_y  = delta_y
            track.counted = 0
            track.num_frames = 0
            track.miss = 0

            track.id = new_id
            track.label = bbox.label
            track.score = bbox.score
            track.sum_scores[bbox.label] += bbox.score

            new_id += 1

            tracks += [track]

            bboxes.remove(bbox)
    
    return tracks

def accumulate_tracks(tracks):
    global tracks_all
    
    for track in tracks:
        track_found = False
        for track_set in tracks_all:
            if track.id == track_set[0].id:
                track_found = True
                track_set += [deepcopy(track)]
        if not track_found:
            tracks_all += [[deepcopy(track)]]

    for track_set in tracks_all:
        track_found = False
        for track in tracks:
            if track.id == track_set[0].id:
                track_found = True
        if not track_found:
            tracks_all.remove(track_set)

def show_tracks(tracks_all, image):
    line_width = 2
    LABELS = ['motorbike/bicycle', 'three-wheeler', 'car/van', 'truck']
    
    image = deepcopy(image)
    H, W, C = image.shape
    for track_set in tracks_all:
        track = track_set[-1]
        
        ''' Old boxes '''
        if not track.counted:
            if len(track_set) > 1:
                '''Old real box in black'''
                track = track_set[-2]
                xmin = int((track.xmin_upd - track.delta_x) * W)
                ymin = int((track.ymin_upd - track.delta_y) * H)
                xmax = int((track.xmax_upd - track.delta_x) * W)
                ymax = int((track.ymax_upd - track.delta_y) * H)

                image = cv2.rectangle(image, (xmin, ymin), (xmax, ymax), (0, 0, 0), line_width)

                '''Updated old box in red'''
                xmin_upd = int(track.xmin_upd * W)
                ymin_upd = int(track.ymin_upd * H)
                xmax_upd = int(track.xmax_upd * W)
                ymax_upd = int(track.ymax_upd * H)

                image = cv2.rectangle(image, (xmin_upd, ymin_upd), (xmax_upd, ymax_upd), (0, 0, 255), line_width)

        '''
        New Box
        '''
        track = track_set[-1]
        if track.counted:
            color = (255, 0, 0)
        else:
            color = (0, 255, 0)
            
        track = track_set[-1]
        xmin = int((track.xmin_upd - track.delta_x) * W)
        ymin = int((track.ymin_upd - track.delta_y) * H)
        xmax = int((track.xmax_upd - track.delta_x) * W)
        ymax = int((track.ymax_upd - track.delta_y) * H)

        image = cv2.rectangle(image, (xmin, ymin), (xmax, ymax), color, line_width)
        
        '''Label and Confidence'''
        cv2.putText(image,
                    'ID:' + str(track.id) + ' ' + LABELS[track.label] + ' ' + format(track.score, '.3f'),
                    (xmin, ymin - 13),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1e-3 * H,
                    color, 1)
        
        '''Path in yellow'''
        start_point = None
        for track in track_set:
            xmin = int((track.xmin_upd - track.delta_x) * W)
            ymin = int((track.ymin_upd - track.delta_y) * H)
            xmax = int((track.xmax_upd - track.delta_x) * W)
            ymax = int((track.ymax_upd - track.delta_y) * H)
        
            end_point = ( int((xmin+xmax)/2),ymax) # Bottom mid point
            
            if start_point != None:
                image = cv2.line(image, start_point, end_point, (0, 255, 255), line_width) 
                
            start_point = end_point
        
    return image
    # cv2.imshow('video', image)
    # if cv2.waitKey(25) & 0xFF == ord('q'):
    #   break

phase_counts = [70,15,1,1]
PHASE_GREENS_STATIC = (17, 12, 17, 7)
GREEN_DELTA = 20
AVG_CYCLES = 1
GREEN_MAX = 27
GREEN_MIN = 7
TOTAL_GREEN = sum(PHASE_GREENS_STATIC)
NUM_PHASES = 4
TOTAL_GREEN_DEVIATION = 10
MIN_COUNT = 5

current_greens = [0,0,0,0]
sum_excess = 0
sum_valid = 0

if (TOTAL_GREEN < NUM_PHASES * GREEN_MIN) or (TOTAL_GREEN > NUM_PHASES * GREEN_MAX):
    print("Invalid times")
    
def assign_green(green,phase_i):
    global sum_excess
    green = round(green)
    if green > GREEN_MAX:
        sum_excess += GREEN_MAX - green
        current_greens[phase_i] = GREEN_MAX
    elif green < GREEN_MIN:
        sum_excess -= GREEN_MIN - green
        current_greens[phase_i] = GREEN_MIN
    else:
        current_greens[phase_i] = green

def calculate_greens():
    global phase_counts, sum_excess, sum_valid
    sum_count = 0
    for phase_i in range(NUM_PHASES):
        sum_count += phase_counts[phase_i]
        
    
    for phase_i in range(NUM_PHASES):
        if sum_count < MIN_COUNT:
            current_greens[phase_i] = PHASE_GREENS_STATIC[phase_i]
            continue
            
        ratio = phase_counts[phase_i] / sum_count
        green = PHASE_GREENS_STATIC[phase_i] + GREEN_DELTA * ratio - float(GREEN_DELTA) / float(NUM_PHASES)
        assign_green(green,phase_i)

    while (abs(sum_excess) > TOTAL_GREEN_DEVIATION):
        sum_valid = TOTAL_GREEN - sum_excess

        for phase_i in range(NUM_PHASES):
            green = current_greens[phase_i]
            if GREEN_MIN < green and green < GREEN_MAX:
                if sum_valid ==0:
                    break
                excess = sum_excess * green / sum_valid
                sum_excess -= excess
                green += excess
                assign_green(green, phase_i)
    
    phase_counts = [0,0,0,0]
    sum_excess = 0
    sum_valid = 0
    



# if __name__ == "__main__":
#     # global tracks_all

#     boxes_all = pickle.load(open('bboxes_merged.pickle', 'rb'))

#     filenames = glob('./track_frames/*')


#     for i in range(len(filenames)):
#         frame = cv2.imread(filenames[i])
#         tracks = track_vehicles(boxes_all[i])
#         accumulate_tracks(tracks)
        
#         H,W,C = frame.shape
#         frame = cv2.resize(frame, (W*3,H*3))

#         image = show_tracks(tracks_all, frame)
        
#         cv2.imshow('video', image)
#         if cv2.waitKey(400) & 0xFF == ord('q'):
#             break
        
#         '''
#         Delete tracks
#         '''
#         for track_set in tracks_all:
#             if track_set[-1].counted:
#                 tracks_all.remove(track_set)
        

# print("hello")



if __name__ == '__main__':
    cap = cv2.VideoCapture('day.avi')
    out = cv2.VideoWriter('night_track_3.avi', cv2.VideoWriter_fourcc(
        'M', 'J', 'P', 'G'), 10, (1280, 720))

    # os.system(
    #     f"gcc -c {C_FILENAME}.c && gcc -shared -o {C_FILENAME}.so {C_FILENAME}.o")
    # libc = ctypes.CDLL(f"./{C_FILENAME}.so")

    yolo = YOLOv2_Modified(obj_threshold=0.3,nms_threshold=0.3)

    i = 0

    try:

        while True:
            ret, frame = cap.read()

            i+= 1
            # print(i)
            if i%5:
                continue

            if i == 300:
                calculate_greens()
                print("Static Green times: ", PHASE_GREENS_STATIC)
                print("Suggested Green times: ", current_greens)


            if ret == True:
                frame1 = deepcopy(frame)
                frame1 = 255*(frame/255)**(1/1.7)
                frame1 = frame.astype(np.uint8)
                bboxes = yolo.predict(frame1, show=False, crop=False)
                # bboxes_array = bboxes_to_array(bboxes)
                # tracks_array = interface(
                #     in_data=bboxes_array,
                #     fn_name='tracking_interface',
                #     libc=libc,
                #     num_limit=100
                # )

                # tracks = array_to_tracks(tracks_array)
                tracks = track_vehicles(bboxes)
                accumulate_tracks(tracks)
                image = show_tracks(tracks_all, frame)

                out.write(image)
                cv2.imshow('frame', image)

                if cv2.waitKey(25) & 0xFF == ord('q'):
                    break

        # Break the loop
            else:
                break
    except:
        pass
    