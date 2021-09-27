'''
Functions for threaded streaming
'''

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2021"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Production"

import os
import cv2
import sys
import logging

from algorithm.profiling import profile
import numpy as np
from threading import Thread, Event
import copy
import base64
import requests
from cnn.bbox_utils import BoundBox

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

def stream(cap, frame_info, frame_valid, frame_consumed, back_stream, TRACKING_FPS_FACTOR_INT):
    '''
    Next frame is "grab"bed (fast), while incrementing frame_i
    When frame_i hits tracking, wait until frame is consumed by main thread and update it
    frame object is not created, just data is overwritten (fast)
    '''
    
    frame_bgr = copy.copy(frame_info['frame_cnn'])
    cnn_h, cnn_w, _ = frame_bgr.shape

    while True:
        frame_info['i'] += 1

        logging.debug(frame_info['i'])

        if not cap.grab():
            frame_consumed.wait()
            frame_info['frame'] = None
            if not back_stream.e_valid_raw.is_set():
                back_stream.raw_in.send(None)
            frame_valid.set()
            frame_consumed.clear()

            logging.debug('stream done, exiting')
            return
        
        if frame_info['i'] % TRACKING_FPS_FACTOR_INT == 0:
            frame_consumed.wait()

            cap.retrieve(frame_info['frame'])
            cv2.resize(src=frame_info['frame'],dsize=(cnn_w, cnn_h), dst=frame_bgr)
            cv2.cvtColor(src=frame_bgr,code=cv2.COLOR_BGR2RGB, dst=frame_info['frame_cnn'])

            '''
            If out frame is needed
            '''
            if not back_stream.e_valid_raw.is_set():
                logging.debug('raw is clear')
                frame_visual_out = cv2.resize(src=frame_info['frame'],dsize=frame_info['visual_wh'])
                back_stream.raw_in.send(frame_visual_out)
                logging.debug('setting raw')
                back_stream.e_valid_raw.set()

            frame_valid.set()
            frame_consumed.clear()

def stream_predict_wrapper(*args, **kwargs):
    stream_predict(*args, **kwargs)

@profile
def stream_predict(stream_info, config, in_bboxes, back_stream):

    logging.info(f"Starting new stream from: {stream_info['PATH']}")

    '''
    Streaming thread updates these mutable values. 
    '''
    cap = cv2.VideoCapture(stream_info['PATH'])
    frame_valid = Event()
    frame_consumed = Event()
    frame_consumed.set()
    frame_info = {
        'i': 0,
        'frame': np.empty(shape=(stream_info['HEIGHT'],stream_info['WIDTH'],3), dtype=np.uint8),
        'frame_cnn': np.empty(shape=(config.CNN_H_IN,config.CNN_W_IN,3), dtype=np.uint8),
        'visual_wh': tuple(config.WH_SHOW)
        }
    Thread(target=stream,args=(cap,frame_info,frame_valid,frame_consumed,back_stream,stream_info['TRACKING_FPS_FACTOR_INT'])).start()

    while True:
        frame_valid.wait()

        if frame_info['frame'] is None:
            in_bboxes.send(None)
            break
        
        frame_i_recv = frame_info['i']
        frame_cnn = np.copy(frame_info['frame_cnn'])

        im_bytes = frame_cnn.tobytes()
        img_str = base64.b64encode(im_bytes).decode()
        req = {'image': img_str}

        for _ in range(10):
            try:
                out_enc = resp.json()['out']
                resp = requests.post(url=config.LAMBDA_ENDPOINT, json=req)
                out_bin = base64.b64decode(out_enc)
                pred = np.frombuffer(out_bin, dtype=np.float32).reshape((-1,len(config.LABELS)+5))
                bboxes = [BoundBox(arr) for arr in pred]

                in_bboxes.send((frame_i_recv, bboxes))

                frame_valid.clear()
                frame_consumed.set()
                break
            except KeyError:
                logging.critical("stream_predict: out_enc does not have key 'out'")
    
    cap.release()

def get_stream_info(path, TRACKING_FPS_APPROX):
    cap = cv2.VideoCapture(path)

    if cap is None:
        return None

    if not cap.isOpened():
        return None

    '''
    Fractional Tracking FPS

    * Say, cap.fps = 10 and TRACKING_FPS_APPROX = 3
    * self.TRACKING_FPS_FACTOR = int(10/3) = int(3.3) = 3
    * We choose one every three frames out of 10 frames a second
    * Hence, resulting actual FPS is 3.3 (= fps/int_factor), not 3
    * 3.3 should be used to measure velocity and all
    '''
    
    VIDEO_FPS = cap.get(cv2.CAP_PROP_FPS)
    TRACKING_FPS_FACTOR_INT =  round(VIDEO_FPS/TRACKING_FPS_APPROX)
    TRACKING_FPS = VIDEO_FPS / TRACKING_FPS_FACTOR_INT

    stream_info = {
        'FILENAME': os.path.splitext(os.path.basename(path))[0],
        'PATH': path,
        'WIDTH': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
        'HEIGHT': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
        'VIDEO_FPS': VIDEO_FPS,
        'TRACKING_FPS_FACTOR_INT': TRACKING_FPS_FACTOR_INT,
        'TRACKING_FPS': TRACKING_FPS,
        'COUNTER_FRAMES': TRACKING_FPS//4
    }
    cap.release()

    return stream_info

def extract_frames_from_video(video_path, save_path, FPS_FACTOR):

    for path in [video_path, save_path]:
        logging.debug(path, ' does not exist')
        return

    cap = cv2.VideoCapture(video_path)
    frame_i = 0
    save_i = 0

    while True:
        _, frame = cap.read()
        frame_i += 1

        if frame_i % FPS_FACTOR != 0:
            continue
        if frame is None:
            break
        save_i += 1
        filename = save_path+'debug_'+str(save_i)+'.jpg'
        logging.debug(filename)
        cv2.imwrite(filename, frame)
        cv2.imshow('Tracking', frame)
        cv2.waitKey(25)


if __name__ == '__main__':
    try:
        _, video_path, save_path, FPS_FACTOR = sys.argv
    except:
        logging.debug('using default paths')
        video_path = '../data/stream_input/e_c.MOV'
        save_path = '../data/log/extract_frames/'
        FPS_FACTOR = 3

    extract_frames_from_video(video_path, save_path, FPS_FACTOR)
