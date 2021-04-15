import cv2
import numpy as np
import json
from matplotlib import pyplot as plt
plt.style.use('dark_background')

JSON_PATH = '../data/gui_ref/one_lane.json'
IM_PATH = '../data/gui_ref/one_lane_unmarked.png'

def imshow(im):
    fig, ax = plt.subplots(figsize=(10, 10))
    plt.imshow(im[:,:,::-1])
    plt.tight_layout()
    plt.show()

def get_offset_points(point_in, line_g, offset_d):
    line_g_r = np.sqrt(np.sum(line_g**2))
    line_cos =  line_g[1]/line_g_r
    line_sin = -line_g[0]/line_g_r

    offset_x = offset_d * line_cos
    offset_y = offset_d * line_sin

    offset = np.array([offset_x,offset_y])

    p1_raw = point_in[:2] + offset
    p2_raw = point_in[:2] - offset

    return p1_raw, p2_raw

counters_list = json.load(open(JSON_PATH,'r'))

im_check =  cv2.imread(IM_PATH)
WH = np.array([im_check.shape[1],im_check.shape[0]])
bgr_blue = (255,0,0)
bgr_green = (0,255,0)
bgr_red = (0,0,255)
bgr_light_red = (139,139,255)
bgr_yellow = (0,255,255)

for counter in counters_list:
    out_count_p1_raw = np.int32(np.array(counter['count_line_p1'])*WH)
    out_count_p2_raw = np.int32(np.array(counter['count_line_p2'])*WH)
    out_exit_p1_raw  = np.int32(np.array(counter['exit_line_p1']) *WH)
    out_exit_p2_raw  = np.int32(np.array(counter['exit_line_p2']) *WH)
    out_speed_p1_raw = np.int32(np.array(counter['speed_line_p1'])*WH)
    out_speed_p2_raw = np.int32(np.array(counter['speed_line_p2'])*WH)
    out_flow_g = np.array(counter['flow_g'])

    out_count_pc_raw = (out_count_p1_raw + out_count_p2_raw)/2
    out_count_len = np.sqrt(np.sum((out_count_p1_raw-out_count_p2_raw)**2))
    flow_offset_d = out_count_len/8
    out_flow_p1_raw, out_flow_p2_raw = get_offset_points(out_count_pc_raw, out_flow_g, flow_offset_d)

    im_check = cv2.line(im_check, tuple(out_count_p1_raw),tuple(out_count_p2_raw), bgr_blue, 10)
    im_check = cv2.arrowedLine(im_check, tuple(out_flow_p1_raw.astype(np.int)),tuple(out_flow_p2_raw.astype(np.int)), bgr_green, 10)
    im_check = cv2.line(im_check, tuple(out_exit_p1_raw),tuple(out_exit_p2_raw), bgr_red, 10)
    im_check = cv2.line(im_check,tuple(out_exit_p1_raw),tuple(out_count_p1_raw), bgr_light_red, 10)
    im_check = cv2.line(im_check,tuple(out_exit_p2_raw),tuple(out_count_p2_raw), bgr_light_red, 10)
    
    if counter['is_speed']:
        im_check = cv2.line(im_check,tuple(out_speed_p1_raw),tuple(out_speed_p2_raw), bgr_yellow, 10)

imshow(im_check)