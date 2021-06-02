#!/usr/bin/env python
'''
Given a directory of videos, print analytics in terminal
'''

from cProfile import label
import os
import logging
import cv2
import time
import argparse
import copy
import json
import pprint

from cnn.yolov5 import CNN
from config import Config
from streamer.streamers import File_Streamer
from other.drawing import Drawing
from profiling.profiling import profile

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2020"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Development"

config = Config()

'''
Command line arguments
'''
parser = argparse.ArgumentParser()
parser.add_argument('--server', dest='is_server', action='store_const',
                    const=True, default=False,
                    help='To be given when runnign from server')
parser.add_argument("-l", "--log", default="INFO",
                    help=("Provide logging level. Example --log WARNING', default='INFO'"))

args = parser.parse_args()

'''
Configure Logging
'''
log_level_str = args.log
log_level_num = getattr(logging, log_level_str.upper())
log_dir = f"{config.LOG_PATH}logs"
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
time_str = time.strftime('%Y-%m-%d--%H-%M', time.localtime(time.time()))
logging.basicConfig(filename=f"{log_dir}/{time_str}_{log_level_str}.log",
                    level=log_level_num)
logging.getLogger().addHandler(logging.StreamHandler())

# Suppress Tensorflow warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)

'''
Server
'''
if args.is_server:
    config.SHOW_TRACKING = False

    import flask, boto3, threading, ast
    from flask_cors import CORS, cross_origin

    app = flask.Flask(__name__)
    app.config["DEBUG"] = __debug__

    s3_client = boto3.client('s3', 
                      aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
                      aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
                      region_name=config.AWS_REGION)

    if not os.path.exists(config.USER_UPLOAD_PATH):
        os.makedirs(config.USER_UPLOAD_PATH)

    app.config["CORS_HEADERS"] = "Content-Type"
    cors = CORS(app, resources={r"/api/*": {"origins": "*"}})

    def run_flask_app():
        app.run(host='0.0.0.0', debug=True, use_reloader=False)

    @app.route("/", methods=["POST"])
    def home():
        return "<h1>Use API endpoints instead</h1>"

    @app.route("/api/v1/echo", methods=["POST"])
    def echo():
        return flask.request.data.decode("UTF-8")

    @app.route("/api/v1/get_thumbnails", methods=["POST"])
    def get_thumbnails():
        
        filename =  flask.request.data.decode("UTF-8")
        s3_client.download_file("abrutechtest", f"uploads/{filename}", config.USER_UPLOAD_PATH+filename)

        cap = cv2.VideoCapture(config.USER_UPLOAD_PATH+filename)
        frame_i = 0
        s3_paths = []
        while(cap.isOpened()):
            ret, frame = cap.read()
            if ret:
                frame_i += 1
                if not frame_i % 100:
                    break
                elif not frame_i % 10:
                    frame = cv2.resize(frame, (640,384))
                    local_path = f"{config.USER_UPLOAD_PATH}{filename}_{frame_i}.jpg"
                    cv2.imwrite(local_path,frame)

                    s3_path = f"thumbnails/{filename}_{frame_i}.jpg"

                    s3_client.upload_file(local_path, "abrutechtest", s3_path)
                    s3_paths += [s3_path]
                
        return {'paths': s3_paths}

    @app.route("/api/v1/streams_config", methods=["POST"])
    def streams_config():
        global streams_config_dict

        try:
            data = flask.request.data.decode("UTF-8")

            s3_dict = json.loads(data)
            for stream in s3_dict:
                stream['path'] = config.USER_UPLOAD_PATH + stream['path']

            streams_config_dict = s3_dict
            return "OK"
        
        except Exception as e:
            return str(e)

    @app.route('/api/v1/get_info_all_time', methods=['POST'])
    def get_info_all_time():
        global info_all_time, streams_config_dict
        while info_all_time == {}:
            pass
        
        if streams_config_dict is None:
            print('all done')
            print('all done')
            return 'done'
        else:
            return get_avg_dict(info_all_time)

    @app.route('/api/v1/get_info_period', methods=['POST'])
    def get_info_period():
        global info_period, streams_config_dict
        while info_period == {}:
            pass
    
        if streams_config_dict is None:
            print('period done')
            return 'done'
        else:
            return get_avg_dict(info_period)

@profile
def run_analytics(streams_dicts):
    global config, info_all_time, info_period

    cnn = CNN(config)

    config.STREAMS_DICTS = streams_dicts
    streamers = [File_Streamer(STREAM_CONFIG_DICT=d,config=config) for d in streams_dicts]

    info_template = {
        streamer.label: {
            counter.label: {
                'counts': {vehicle_label: 0 for vehicle_label in config.LABELS},
                'sum_speed_kmph': 0,
                'sum_time_headway_s': 0,
                'sum_space_headway_m': 0
            } for counter in streamer.sensor.COUNTERS
    } for streamer in streamers}

    info_all_time = copy.deepcopy(info_template)

    '''
    For every stream
    '''
    for streamer in streamers:
        logging.info(f"Starting new stream: {streamer.STREAM_NAME}")

        '''
        For every frame
        '''
        while True:
            frame = streamer.get_frame()

            if frame is None:  # Done
                if config.SAVE_TRACKING_VIDEO:
                    streamer.video_writer.release()
                break

            debug_frame = copy.deepcopy(frame) if __debug__ else None

            bboxes = cnn.predict_bboxes(frame)

            streamer.sensor.tracker.track(bboxes=bboxes,
                                          frame=frame)

            info_frame = copy.deepcopy(info_template)
            streamer.sensor.measure(acc_dict=info_frame[streamer.label])

            '''
            Accumulate counts
            '''
            if not streamer.frame_i % streamer.COUNT_RESET_FRAMES:
                info_period[streamer.label] = copy.deepcopy(info_template[streamer.label])

            for c in info_all_time[streamer.label]:
                for key in info_all_time[streamer.label][c]:
                    if key == 'counts':
                        for v in info_all_time[streamer.label][c][key]:
                            info_all_time[streamer.label][c][key][v] += info_frame[streamer.label][c][key][v]
                            info_period[streamer.label][c][key][v] += info_frame[streamer.label][c][key][v]
                    else:
                        info_all_time[streamer.label][c][key] += info_frame[streamer.label][c][key]
                        info_period[streamer.label][c][key] += info_frame[streamer.label][c][key]                

            if __debug__:
                for vehicle in streamer.sensor.counted_infos:
                    logging.info(vehicle)

                '''
                Print non zero values of all time count dictionary
                '''
                print_dict = {}
                for s in info_all_time:
                    ds = {}
                    for c in info_all_time[s]:
                        dsc = {}
                        for key in info_all_time[s][c]:
                            if key == 'counts':
                                dsck_counts = {}
                                for v in info_all_time[s][c][key]:
                                    if info_all_time[s][c][key][v] != 0:
                                        dsck_counts[v] = info_all_time[s][c][key][v]
                                if dsck_counts != {}:
                                    dsc['counts'] = dsck_counts
                            else:
                                if info_all_time[s][c][key] != 0:
                                    dsc[key] = info_all_time[s][c][key]
                        if dsc != {}:
                            ds[c] = dsc
                    if ds != {}:
                        print_dict[s] = ds
                pprint.pprint(print_dict)

                json.dump(get_avg_dict(info_all_time), open('avg_dict.json', 'w'))

                Drawing.visual_debug(frame=debug_frame,
                                    bboxes=bboxes,
                                    streamer=streamer,
                                    config=config)
                streamer.save_count += 1
                
                streamer.sensor.counted_infos = []

    if config.SHOW_TRACKING:
        cv2.destroyAllWindows()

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

if __name__ == "__main__":
    global streams_config_dict, info_all_time, info_period

    if args.is_server:
        flask_thread = threading.Thread(target=run_flask_app, daemon=True)
        flask_thread.start()
        print("Started in SERVER mode")
    else:
        print("Started in LOCAL mode")

    while True:
        streams_config_dict = None
        info_all_time = {}
        info_period = {}

        if args.is_server:
            while streams_config_dict is None:
                pass
            run_analytics.unwrapped(streams_config_dict) # disable profile
        else:
            streams_config_dict = json.load(open('data/side.json','r'))
            run_analytics(streams_config_dict)

        print("Restarting loop")
