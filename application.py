#!/usr/bin/env python
'''
Given a directory of videos, print analytics in terminal
'''

import os
import logging
import cv2
import time
import argparse
import json

from config import Config
from algorithm.streamers import Streamer
from algorithm.analytics import run_analytics
from algorithm.interface import get_avg_dict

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

    import flask, threading
    from flask_cors import CORS, cross_origin

    app = flask.Flask(__name__)
    app.config["DEBUG"] = __debug__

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
        import boto3
        
        filename =  flask.request.data.decode("UTF-8")

        s3_client = boto3.client('s3', 
                      aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
                      aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
                      region_name=config.AWS_REGION)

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
        global streamers

        data = flask.request.data.decode("UTF-8")

        s3_dict = json.loads(data)
        for stream in s3_dict:
            stream['path'] = config.USER_UPLOAD_PATH + stream['path']

        try:
            streamers = [Streamer(STREAM_CONFIG_DICT=d,config=config) for d in s3_dict]
            return "OK"
        except Exception as e:
            return str(e)

    @app.route('/api/v1/get_info_all_time', methods=['POST'])
    def get_info_all_time():
        global info_all_time, streamers
        while info_all_time == {}:
            pass
        
        if streamers is None:
            print('all done')
            print('all done')
            return 'done'
        else:
            return get_avg_dict(info_all_time)

    @app.route('/api/v1/get_info_period', methods=['POST'])
    def get_info_period():
        global info_period, streamers
        while info_period == {}:
            pass
    
        if streamers is None:
            print('period done')
            return 'done'
        else:
            return get_avg_dict(info_period)

if __name__ == "__main__":
    global streamers, info_all_time, info_period

    streamers = None
    info_all_time = {}
    info_period = {}

    if args.is_server:
        flask_thread = threading.Thread(target=run_flask_app, daemon=True)
        flask_thread.start()
        print("Started in SERVER mode")

        while True:
            while streamers is None:
                pass

            run_analytics.unwrapped(streamers,info_all_time,info_period,config) # disable profile

            streamers = None
            info_all_time = {}
            info_period = {}
            print("Restarting loop")
    else:
        print("Started in LOCAL mode")
        streams_config_dict = json.load(open(config.TEST_DICT_PATH,'r'))

        try:
            streamers = [Streamer(STREAM_CONFIG_DICT=d,config=config) for d in streams_config_dict]
            run_analytics(streamers,info_all_time,info_period,config)
        except Exception as e:
            logging.critical(str(e))

