from utils import BoundBox
import pickle
import ctypes
from numpy.ctypeslib import ndpointer
import numpy as np
import os
import cv2
from copy import deepcopy
# from c_algo import Track, get_iou, get_interval_overlap
import pickle
from glob import glob
from Class_Modified_YoloV2 import YOLOv2_Modified
# from utils import draw_boxes

NUM_CLASSES = 4
LABELS = ['motorbike/bicycle', 'three-wheeler', 'car/van', 'truck']


def get_interval_overlap(a1, a2, b1, b2):
    if b1 < a1:
        if b2 < a1:
            return 0
        else:
            return min(a2, b2) - a1
    else:
        if a2 < b1:
            return 0
        else:
            return min(a2, b2) - b1


def get_iou(bbox, track):

    intersect_w = get_interval_overlap(
        bbox.xmin, bbox.xmax, track.xmin_upd, track.xmax_upd)
    intersect_h = get_interval_overlap(
        bbox.ymin, bbox.ymax, track.ymin_upd, track.ymax_upd)

    intersect = intersect_w * intersect_h

    w1, h1 = bbox.xmax-bbox.xmin, bbox.ymax-bbox.ymin
    w2, h2 = track.xmax_upd-track.xmin_upd, track.ymax_upd-track.ymin_upd

    union = w1*h1 + w2*h2 - intersect

    return float(intersect) / union


class Track:
    def __init__(
            self,
            id=0,
            delta_x=0,
            delta_y=0,
            miss=0,
            label=-1,
            score=0,
            counted=0,
            num_frames=0,
            xmin_upd=0,
            ymin_upd=0,
            xmax_upd=0,
            ymax_upd=0,
            xmin=0,
            ymin=0,
            xmax=0,
            ymax=0):

        self.id = id
        self.delta_x = delta_x
        self.delta_y = delta_y
        self.miss = miss

        self.label = label
        self.score = score
        self.counted = counted
        self.num_frames = num_frames

        self.xmin_upd = xmin_upd
        self.ymin_upd = ymin_upd
        self.xmax_upd = xmax_upd
        self.ymax_upd = ymax_upd

        self.xmin = xmin
        self.ymin = ymin
        self.xmax = xmax
        self.ymax = ymax

        self.way = -1
        self.sum_scores = [0]*NUM_CLASSES


def bboxes_to_array(bboxes):
    arr = []
    for bbox in bboxes:
        arr += [float(bbox.xmin)]
        arr += [float(bbox.ymin)]
        arr += [float(bbox.xmax)]
        arr += [float(bbox.ymax)]
        arr += [float(bbox.label)]
        arr += [float(bbox.score)]
    return np.array(arr, dtype=np.float32)


def array_to_tracks(arr):
    tracks = []

    i = 0
    while i < len(arr):
        track = Track()

        track.id = int(arr[i])
        i += 1
        track.delta_x = arr[i]
        i += 1
        track.delta_y = arr[i]
        i += 1
        track.miss = int(arr[i])
        i += 1

        track.label = int(arr[i])
        i += 1
        track.score = arr[i]
        i += 1
        track.counted = int(arr[i])
        i += 1
        track.num_frames = int(arr[i])
        i += 1

        track.xmin_upd = arr[i]
        i += 1
        track.ymin_upd = arr[i]
        i += 1
        track.xmax_upd = arr[i]
        i += 1
        track.ymax_upd = arr[i]
        i += 1

        track.xmin = track.xmin_upd - track.delta_x
        track.xmax = track.xmax_upd - track.delta_x
        track.ymin = track.ymin_upd - track.delta_y
        track.ymax = track.ymax_upd - track.delta_y

        tracks += [track]

    return tracks


def print_tracks(tracks):
    print("\nPrinting from Python code")
    print("\nid\tdel_x\tdel_y\tmiss\tlabel\tscore\tcounted\tn_fram\txmin_u\tymin_u\txmax_u\tymax_u\tsum_scores")
    for t in tracks:
        print(
            f"{t.id}\t{t.delta_x:.3f}\t{t.delta_y:.3f}\t{t.miss}\t{t.label}\t{t.score:.3f}\t{t.counted}\t{t.num_frames}\t{t.xmin_upd:.3f}\t{t.ymin_upd:.3f}\t{t.xmax_upd:.3f}\t{t.ymax_upd:.3f}\t")


def interface(in_data, fn_name, libc, num_limit=1000):
    in_data = np.array(in_data, dtype=np.float32)
    out_data = np.zeros(num_limit, dtype=np.float32)
    out_len = np.zeros(1, dtype=np.float32)

    getattr(libc, fn_name)(ctypes.c_int(len(in_data)),
                           ctypes.c_void_p(in_data.ctypes.data),
                           ctypes.c_void_p(out_len.ctypes.data),
                           ctypes.c_void_p(out_data.ctypes.data))
    out_data = out_data[:int(out_len)]

    return out_data


tracks_all = []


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

                image = cv2.rectangle(
                    image, (xmin, ymin), (xmax, ymax), (0, 0, 0), line_width)

                '''Updated old box in red'''
                xmin_upd = int(track.xmin_upd * W)
                ymin_upd = int(track.ymin_upd * H)
                xmax_upd = int(track.xmax_upd * W)
                ymax_upd = int(track.ymax_upd * H)

                image = cv2.rectangle(
                    image, (xmin_upd, ymin_upd), (xmax_upd, ymax_upd), (0, 0, 255), line_width)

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

        image = cv2.rectangle(image, (xmin, ymin),
                              (xmax, ymax), color, line_width)

        '''Label and Confidence'''
        cv2.putText(image,
                    'ID:' + str(track.id) + ' ' +
                    LABELS[track.label] + ' ' + format(track.score, '.3f'),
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

            end_point = (int((xmin+xmax)/2), ymax)  # Bottom mid point

            if start_point != None:
                image = cv2.line(image, start_point, end_point,
                                 (0, 255, 255), line_width)

            start_point = end_point

    return image
    # cv2.imshow('video', image)
    # if cv2.waitKey(25) & 0xFF == ord('q'):
    #   break


def draw_boxes(image, boxes, labels):
    image = deepcopy(image)
    image_h, image_w, _ = image.shape
    # print('boxes = ', boxes)
    for box in boxes:
        try:
            xmin = int(box.xmin_upd*image_w)
            ymin = int(box.ymin_upd*image_h)
            xmax = int(box.xmax_upd*image_w)
            ymax = int(box.ymax_upd*image_h)
        except:
            xmin = int(box.xmin*image_w)
            ymin = int(box.ymin*image_h)
            xmax = int(box.xmax*image_w)
            ymax = int(box.ymax*image_h)

        cv2.rectangle(image, (xmin, ymin), (xmax, ymax), (0, 255, 0), 1)
        cv2.putText(image,
                    labels[box.label] + ' ' + str(box.score),
                    (xmin, ymin - 13),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1e-3 * image_h,
                    (0, 255, 0), 1)

    return image


C_FILENAME = 'tracking'

if False:
    # if __name__ != '__main__':
    # global tracks_all

    boxes_all = pickle.load(open('bboxes_merged.pickle', 'rb'))

    filenames = glob('./track_frames/*')
    filenames.sort()

    # for f in filenames:
    #     print(f + '\n')

    # a = input('a')

    os.system(
        f"gcc -c {C_FILENAME}.c && gcc -shared -o {C_FILENAME}.so {C_FILENAME}.o")
    libc = ctypes.CDLL(f"./{C_FILENAME}.so")

    for i in range(len(filenames)):
        frame = cv2.imread(filenames[i])
        # tracks = track_vehicles(boxes_all[i])

        boxes_list = boxes_all[i]
        bboxes_array = bboxes_to_array(boxes_list)
        tracks_array = interface(
            in_data=bboxes_array,
            fn_name='tracking_interface',
            libc=libc,
            num_limit=100
        )
        tracks = array_to_tracks(tracks_array)
        accumulate_tracks(tracks)

        H, W, C = frame.shape
        frame = cv2.resize(frame, (W*3, H*3))

        image = show_tracks(tracks_all, frame)
        # image = draw_boxes(frame, tra, labels=LABELS)

        cv2.imshow('video', image)
        if cv2.waitKey(400) & 0xFF == ord('q'):
            break

        '''
        Delete tracks
        '''
        for track_set in tracks_all:
            if track_set[-1].counted:
                tracks_all.remove(track_set)


if __name__ == '__main__':
    cap = cv2.VideoCapture('day.avi')
    out = cv2.VideoWriter('day_track.avi', cv2.VideoWriter_fourcc(
        'M', 'J', 'P', 'G'), 10, (1280, 720))

    os.system(
        f"gcc -c {C_FILENAME}.c && gcc -shared -o {C_FILENAME}.so {C_FILENAME}.o")
    libc = ctypes.CDLL(f"./{C_FILENAME}.so")

    yolo = YOLOv2_Modified()

    i = 0

    while True:
        ret, frame = cap.read()

        # i+= 1
        # if i%3:
        #     continue

        if ret == True:
            bboxes = yolo.predict(frame, show=False, crop=False)
            bboxes_array = bboxes_to_array(bboxes)
            tracks_array = interface(
                in_data=bboxes_array,
                fn_name='tracking_interface',
                libc=libc,
                num_limit=100
            )
            tracks = array_to_tracks(tracks_array)
            accumulate_tracks(tracks)
            image = show_tracks(tracks_all, frame)

            out.write(image)
            cv2.imshow('frame', frame)

            if cv2.waitKey(25) & 0xFF == ord('q'):
                break

    # Break the loop
        else:
            break
