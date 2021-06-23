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
import numpy as np

from config import Config
from algorithm.streamers import Streamer
from algorithm.analytics import run_analytics
from algorithm.interface import Data_Dict
from algorithm.drawing import Drawing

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
    app.data = { 
        'info_all_time': None,'info_period': None,
        'visual': {'frame' : None,'bboxes' : None, 'streamer' : None}
        }

    if not os.path.exists(config.USER_UPLOAD_PATH):
        os.makedirs(config.USER_UPLOAD_PATH)

    app.config["CORS_HEADERS"] = "Content-Type"
    cors = CORS(app, resources={r"/api/*": {"origins": "*"}})

    def run_flask_app():
        app.run(host='0.0.0.0', debug=True, use_reloader=False)

    @app.route("/api/v1/echo", methods=["POST"])
    def echo():
        return flask.request.data.decode("UTF-8")

    @app.route("/api/v1/get_thumbnails", methods=["POST"])
    def get_thumbnails():
        import boto3

        try:
            req_dict =  json.loads(flask.request.data.decode("UTF-8"))

            filenames = req_dict['filenames']
            height = req_dict['height']
            width = req_dict['width']
            frames_between = req_dict['frames_between']
            num_thumbnails = req_dict['num_thumbnails']
        except:
            return "Format is \{ filenames:['f1.mp4', 'f2.mp4'], 'height':384, 'width':640, 'num_thumbnails':10, 'frames_between':10\} "

        s3_client = boto3.client('s3', 
                      aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
                      aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
                      region_name=config.AWS_REGION)
        
        s3_paths_dict = {}
        for filename in filenames:
            '''
            Download each file from s3 to ec2, check if videos
            '''
            s3_client.download_file("abrutechtest", f"uploads/{filename}", config.USER_UPLOAD_PATH+filename)

            cap = cv2.VideoCapture(config.USER_UPLOAD_PATH+filename)

            if cap is None or not cap.isOpened():
                s3_paths_dict[filename] = "not_video"
                continue

            frame_i = 0
            s3_paths_dict[filename] = []
            while(cap.isOpened()):
                ret, frame = cap.read()
                if ret:
                    frame_i += 1
                    if not frame_i % (frames_between*num_thumbnails):
                        break
                    elif not frame_i % frames_between:
                        frame = cv2.resize(frame, (width,height))
                        local_path = f"{config.USER_UPLOAD_PATH}{filename}_{frame_i}.jpg"
                        cv2.imwrite(local_path,frame)

                        s3_path = f"thumbnails/{filename}_{frame_i}.jpg"

                        s3_client.upload_file(local_path, "abrutechtest", s3_path)
                        s3_paths_dict[filename] += [s3_path]
        return s3_paths_dict

    @app.route("/api/v1/streams_config", methods=["POST"])
    def streams_config():
        global streamers

        if streamers is not None:
            return "BUSY"

        try:
            data = flask.request.data.decode("UTF-8")

            s3_dict = json.loads(data)
            for stream in s3_dict:
                stream['path'] = config.USER_UPLOAD_PATH + stream['path']

            streamers = [Streamer(STREAM_CONFIG_DICT=d,config=config) for d in s3_dict]
            print(f"s3_dict={s3_dict}")
            return "OK"
        except Exception as e:
            return str(e)

        
    @app.route('/api/v1/get_data_dict', methods=['POST'])
    def get_data_dict():
        global streamers

        req = flask.request.data.decode("UTF-8")
        
        if streamers is None:
            return 'done'
        else:
            if req == 'all_time':
                return app.data['info_all_time'].avg
            elif req == 'period':
                return app.data['info_period'].avg
            else:
                return "Ask only 'all_time' or 'period' "

    def make_tracking_frame():
        while True:
            if app.data['visual']['frame'] is None:
                yield None

            frame = Drawing.draw_all(frame=app.data['visual']['frame'],
                                    bboxes=app.data['visual']['bboxes'],
                                    tracks=app.data['visual']['streamer'].sensor.tracker.tracks,
                                    counters=app.data['visual']['streamer'].sensor.COUNTERS,
                                    config=config)
            result, encimg = cv2.imencode('.webp', frame, [int(cv2.IMWRITE_WEBP_QUALITY), 5])

            response = (b'--frame\r\n'
                        b'Content-Type: image/webp\r\n'
                        b'Content-Length: ' + str(len(encimg)).encode() + b'\r\n'
                        b'\r\n'+ bytearray(encimg) + b'\r\n')

            yield response
            if cv2.waitKey(25) & 0xFF == ord('q'):
                break

    @app.route('/api/v1/get_tracking_frame', methods=['GET'])
    def get_tracking_frame():

        while app.data['visual']['frame'] is None:
            pass

        return flask.Response(make_tracking_frame(), mimetype='multipart/x-mixed-replace; boundary=frame')

    @app.route('/api/v1/get_classes', methods=['POST'])
    def get_classes():
        return {'classes': config.LABELS}

if __name__ == "__main__":
    global streamers

    streamers = None
    if args.is_server:
        flask_thread = threading.Thread(target=run_flask_app, daemon=True)
        flask_thread.start()
        print("Started in SERVER mode")
        
        config.WH_SHOW = np.array([640,360])
        config.START_FRAME_I = 0
        config.SHOW_TRACKING = False
        config.SAVE_TRACKING_VIDEO = False
        config.SAVE_TRACKING_FRAMES = False
        config.SHOW_TRACK = True
        config.SHOW_BBOX_PREDICTED = False
        config.SHOW_DETECTIONS = True

        while True:
            while streamers is None:
                pass
            try:
                app.data = {
                    'info_all_time': Data_Dict(streamers, config),
                    'info_period': Data_Dict(streamers, config),
                    'visual': {'frame' : None,'bboxes' : None, 'streamer' : None}
                }

                run_analytics.unwrapped(streamers, config, app.data) # disable profile
                
            except Exception as e:
                logging.critical(str(e))
                print(str(e))
                print(app.data['info_all_time'])
                print(app.data['info_period'])

            streamers = None
            print("Restarting loop")
    else:
        print("Started in LOCAL mode")
        streams_config_dict = json.load(open(config.TEST_DICT_PATH,'r'))

        try:
            streamers = [Streamer(STREAM_CONFIG_DICT=d,config=config) for d in streams_config_dict]

            data = {
                    'info_all_time': Data_Dict(streamers, config),
                    'info_period': Data_Dict(streamers, config),
                    'visual': {'frame' : None,'bboxes' : None, 'streamer' : None}
                }

            run_analytics(streamers, config, data)

        except Exception as e:
            logging.critical(str(e))

