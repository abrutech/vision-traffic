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

streams_config_dict = None
'''
Server
'''
if args.is_server:
    config.SHOW_TRACKING = False

    import flask, boto3, time

    app = flask.Flask(__name__)
    app.config["DEBUG"] = True

    instance_id = "i-066a03a5a6fd280f1"
    region = "ap-northeast-1"

    ec2_resource = boto3.resource('ec2', region_name=region)
    instance = ec2_resource.Instance(instance_id)

    @app.route('/', methods=['GET'])
    def home():
        return "<h1>Use API endpoints instead</h1>"

    @app.route('/api/v1/echo', methods=['GET'])
    def echo():
        request = flask.request.get_json()
        return request

    @app.route('/api/v1/streams_config', methods=['GET'])
    def streams_config():
        global streams_config_dict
        streams_config_dict = flask.request.get_json()
        return "OK"

    app.run(host='0.0.0.0')

@profile
def run_analytics(streams_dicts):
    global config

    cnn = CNN(config)

    config.STREAMS_DICTS = streams_dicts
    streamers = [File_Streamer(STREAM_CONFIG_DICT=d,config=config) for d in streams_dicts]

    frame_acc_format_dict = {
        streamer.label: {
            counter.label: {
                vehicle_label:{
                    'count': 0,
                    'speed_avg_kmph': 0,
                    'time_headway_avg_s': 0,
                    'space_headway_avg_m': 0
                } for vehicle_label in config.LABELS
            } for counter in streamer.sensor.COUNTERS
    } for streamer in streamers}

    '''
    For every stream
    '''
    for streamer in streamers:
        logging.info(f"Starting new stream: {streamer.STREAM_NAME}")

        '''
        For every frame
        '''
        while True:
            acc_dict = copy.deepcopy(frame_acc_format_dict)

            frame = streamer.get_frame()

            if frame is None:  # Done
                if config.SAVE_TRACKING_VIDEO:
                    streamer.video_writer.release()
                break

            debug_frame = copy.deepcopy(frame) if __debug__ else None

            bboxes = cnn.predict_bboxes(frame)

            streamer.sensor.tracker.track(bboxes=bboxes,
                                          frame=frame)

            streamer.sensor.measure(acc_dict=acc_dict[streamer.label])

            '''
            Average over frame and remove dicts with zeros
            '''
            for counter in streamer.sensor.COUNTERS:
                for label_text in config.LABELS:

                    infos = acc_dict[streamer.label][counter.label][label_text]
                    count = infos['count']

                    if count == 0:
                        acc_dict[streamer.label][counter.label].pop(label_text)
                    else:
                        infos['speed_avg_kmph']      = round(infos['speed_avg_kmph'] / count,2)
                        infos['time_headway_avg_s']  = round(infos['time_headway_avg_s'] / count,2)
                        infos['space_headway_avg_m'] = round(infos['space_headway_avg_m'] / count,2)
                
                if acc_dict[streamer.label][counter.label] == {}:
                    acc_dict[streamer.label].pop(counter.label)
            if acc_dict[streamer.label] == {}:
                acc_dict.pop(streamer.label)

            if __debug__:
                for vehicle in streamer.sensor.counted_infos:
                    logging.info(vehicle)
                pprint.pprint(acc_dict)

                Drawing.visual_debug(frame=debug_frame,
                                    bboxes=bboxes,
                                    streamer=streamer,
                                    config=config)
                streamer.save_count += 1
                
                streamer.sensor.counted_infos = []


    if config.SHOW_TRACKING:
        cv2.destroyAllWindows()

if __name__ == "__main__":
    if args.is_server:
        print("Started in SERVER mode")
    else:
        print("Started in LOCAL mode")


    if args.is_server:
        while streams_config_dict is not None:
            pass
    else:
        streams_config_dict = json.load(open('data/side.json','r'))

    run_analytics(streams_config_dict)
    # run_analytics.unwrapped() # disable profile
