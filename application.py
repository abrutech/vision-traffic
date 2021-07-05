#!/usr/bin/env python
'''
Given a directory of videos, print analytics in terminal
'''

import os
import logging

from flask.globals import session
import cv2
import time
import argparse
import json
import numpy as np
import flask, threading
from flask_cors import CORS
import copy
import boto3
import traceback

from config import Config
from algorithm.session import Session
from algorithm.streamers import get_stream_info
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
Flask App
'''
app = flask.Flask(__name__)
app.config["DEBUG"] = __debug__
Session.sessions_d = Session.sessions_d
Session.done_urls_d = Session.done_urls_d

app.s3_client = boto3.client('s3', 
    aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
    region_name=config.AWS_REGION)

if not os.path.exists(config.USER_UPLOAD_PATH):
    os.makedirs(config.USER_UPLOAD_PATH)
app.config["CORS_HEADERS"] = "Content-Type"
cors = CORS(app, resources={r"/api/*": {"origins": "*"}})

'''
Callback Function
'''

@app.route("/api/v1/echo", methods=["POST"])
def echo():
    return flask.request.data.decode("UTF-8")

@app.route('/api/v1/get_classes/<sid>', methods=['GET'])
def get_classes(sid):
    try:
        if sid == 'all':
            return {'classes': config.LABELS}
        elif sid in Session.sessions_d:
            if Session.sessions_d[sid].classes is None:
                return "not started"
            else:
                return {'classes': Session.sessions_d[sid].classes}
        else:
            return "invalid sid"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/new_session", methods=["POST"])
def new_session():
    try:
        email = flask.request.data.decode("UTF-8")
        
        auth_emails = json.load(open(config.AUTH_EMAILS_PATH,'r'))

        if email in auth_emails:
            session = Session(user_email=email, is_server=args.is_server, config=config)
            return session.sid
        else:
            return "invalid_email"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/verify_sid/<sid>", methods=["POST"])
def verify_sid(sid):
    try:
        print(sid,Session.sessions_d)
        print(Session.sessions_d[sid].status)
        if sid in Session.sessions_d:
            session = Session.sessions_d[sid]
            if session.status == "temp":
                session.status = "verified"
                return "OK"
            else:
                return session.status
        else:
            return "invalid_sid"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/get_session_status/<sid>", methods=["GET"])
def get_session_status(sid):
    try:
        if sid in Session.sessions_d:
            return Session.sessions_d[sid].status
        elif sid in Session.done_urls_d:
            return "finished"
        else:
            return "invalid_sid"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/copy_from_s3/<sid>", methods=["POST"])
def copy_from_s3(sid):
    try:
        req_dict =  json.loads(flask.request.data.decode("UTF-8"))

        return Session.sessions_d[sid].copy_from_s3(
            s3_paths_d = req_dict,
            local_dir=config.USER_UPLOAD_PATH,
            s3_client=app.s3_client)
        # returns validity of each stream
    except KeyError:
        return "Invalid format. Eg: dict = {'sid':<sid>, s3_paths':{'side_tiny':s3_path} }"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/get_thumbnail_paths/<sid>", methods=["GET"])
def get_thumbnails(sid):
    try:
        return Session.sessions_d[sid].get_thumbnail_paths(
            frames_between=int(flask.request.args.get('frames_between')), 
            num_thumbnails=int(flask.request.args.get('num_thumbnails')), 
            width=int(flask.request.args.get('width')), 
            height=int(flask.request.args.get('height')), 
            s3_client=app.s3_client)
        # returns dicts with s3_paths
    except KeyError:
        return ("Invalid format." 
                "Eg: send_dict = {'sid':sid,"
                "'height':384,'width':640,'num_thumbnails':10,'frames_between':10} ")
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/set_count_config/<sid>", methods=["POST"])
def set_count_config(sid):
    try:
        req_dict = json.loads(flask.request.data.decode("UTF-8"))

        if Session.sessions_d[sid].status == 'running':
            return "cannot set classes & interval when session is running"
        else:
            Session.sessions_d[sid].interval_mins = req_dict['interval_mins']
            Session.sessions_d[sid].classes = req_dict['classes']
            return "OK"
    except KeyError:
        return "Invalid format. Eg: d = {'sid':sid,'interval_mins':15,'classes': ['TWL','PER']}"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/set_counters_config/<sid>", methods=["POST"])
def set_counters_config(sid):
    try:
        streams = json.loads(flask.request.data.decode("UTF-8"))
        
        if Session.sessions_d[sid].classes is None:
            return "classes must be set before counters"
        else:
            Session.sessions_d[sid].set_counters_config(streams)
            return "OK"
    except KeyError:
        return "Invalid format. See side.json"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

@app.route("/api/v1/start/<sid>", methods=["POST"])
def start(sid):
    if sid in Session.sessions_d:
        if Session.sessions_d[sid].status == 'verified':
            threading.Thread(target=Session.sessions_d[sid].run, daemon=False).start()
            return "OK"
        else:
            return f"Error, session status: {Session.sessions_d[sid].status}"
    else:
        return "invalid_sid"

@app.route("/api/v1/get_sheets_url/<sid>", methods=["GET"])
def get_sheets_url(sid):
    if sid not in Session.sessions_d:
        if sid in Session.done_urls_d:
            return Session.done_urls_d[sid]
        else:
            return 'invalid sid'
    elif Session.sessions_d[sid].status == 'running':
        return {s:sensor.output.url for s,sensor in Session.sessions_d[sid].sensors_d.items()}
    else:
        return f"session is {Session.sessions_d[sid].status}"
    
@app.route('/api/v1/get_data_dict/<sid>/<info>', methods=['GET'])
def get_data_dict(sid,info):
    try:
        if sid not in Session.sessions_d:
            if sid in Session.done_urls_d:
                return "done"
            else:
                return 'invalid sid'
        elif Session.sessions_d[sid].status != 'running':
            return f"session is {Session.sessions_d[sid].status}"
        else:
            if info == 'all_time':
                return Session.sessions_d[sid].info_all_time.avg
            elif info == 'period':
                return Session.sessions_d[sid].info_interval.avg
            else:
                return "Ask only 'all_time' or 'period' "
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

def yield_tracking_frame(sid,wh,line_thickness,quality,filetype):
    while True:
        try:
            visual_out = Session.sessions_d[sid].visual_out

            if visual_out['frame'] is not None:
                frame = Drawing.draw_all(frame=visual_out['frame'],
                                        bboxes=visual_out['bboxes'],
                                        tracks=visual_out['tracks'],
                                        counters=visual_out['counters'],
                                        size_wh=np.array(wh),
                                        line_thickness=line_thickness,
                                        config=visual_out['config'])
                cv2_filetype_q = int(getattr(cv2,f'IMWRITE_{filetype.upper()}_QUALITY'))
                result, encimg = cv2.imencode(f'.{filetype}', frame, [cv2_filetype_q, quality])

                response = (b'--frame\r\n'
                            b'Content-Type: image/' + filetype.encode() + b'\r\n'
                            b'Content-Length: ' + str(len(encimg)).encode() + b'\r\n'
                            b'\r\n'+ bytearray(encimg) + b'\r\n')
                
                visual_out['frame'] = None
                yield response
        except KeyError:
            pass

@app.route('/api/v1/get_tracking_frame/<sid>', methods=['GET'])
def get_tracking_frame(sid):
    try:
        wh = int(flask.request.args.get('w')), int(flask.request.args.get('h'))
        line_thickness = int(flask.request.args.get('line_thickness'))
        quality = int(flask.request.args.get('quality'))
        filetype = flask.request.args.get('filetype')

        if sid in Session.sessions_d and Session.sessions_d[sid].status=='running':
            response = yield_tracking_frame(sid=sid,wh=wh,line_thickness=line_thickness,quality=quality,filetype=filetype)
            return flask.Response(response, mimetype='multipart/x-mixed-replace; boundary=frame')
        else:
            return "invalid sid"
    except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str

if __name__ == "__main__":

    if args.is_server:

        print("Starting in SERVER mode")

        config.WH_SHOW = np.array([960,540])
        config.START_FRAME_I = 0
        config.SHOW_TRACKING = False
        config.SAVE_TRACKING_VIDEO = False
        config.SAVE_TRACKING_FRAMES = False
        config.SHOW_TRACK = True
        config.SHOW_BBOX_PREDICTED = False
        config.SHOW_DETECTIONS = True

        Session.start_clean_temp()

        while True:
            try:
                app.run(host='0.0.0.0', debug=__debug__, use_reloader=False)
            except KeyboardInterrupt:
                exit()
            except Exception as e:
                e_str = f"Server crashed. Restarting: \n\n{e} \n\n{traceback.format_exc()}"
                logging.critical(e_str)

    else:
        stream_name = 'side_tiny'
        local_path = f'data/video_input/{stream_name}.mp4'
        counters_dicts = json.load(open(f'data/{stream_name}.json','r'))

        # '''
        # 1. Create session 
        # '''
        # email = input("Enter your email, (default:aba's): ")
        # if email == '':
        #     email = 'abarajithan07@gmail.com'
        
        # auth_emails = json.load(open(config.AUTH_EMAILS_PATH,'r'))

        # if email in auth_emails:
        #     session = Session(user_email=email, is_server=args.is_server, config=config)
        #     print("New session created: ", session.sid)
        # else:
        #     print("Email not in list")
        #     exit()

        # '''
        # 2. Verify email
        # '''
        # sid = input("Enter sid from email: ")

        # if sid in Session.sessions_d:
        #     session = Session.sessions_d[sid]
        #     if session.status == "temp":
        #         session.status = "verified"
            
        #     print(sid, session.status)
        # else:
        #     print('Invalid SID')
        #     exit()
        
        session = Session(user_email="abarajithan79@gmail.com", is_server=args.is_server, config=config)
        sid = session.sid
        session.status = "verified"

        '''
        4. Simulate copy from S3
        '''
        Session.sessions_d[sid].stream_info_d[stream_name] = get_stream_info(local_path,config.TRACKING_FPS_APPROX)

        '''
        6. Set count config
        '''
        classes = copy.copy(config.LABELS)
        classes.remove('PER')

        Session.sessions_d[sid].interval_mins = 0.05
        Session.sessions_d[sid].classes = classes

        '''
        7. Set counters config
        '''
        Session.sessions_d[sid].set_counters_config(counters_dicts)
        
        '''
        8. Start
        '''
        if __debug__:
            Session.sessions_d[sid].profiled_run()
        else:
            Session.sessions_d[sid].run()

        if config.SHOW_TRACKING:
            cv2.destroyAllWindows()