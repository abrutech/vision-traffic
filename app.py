import os
import logging
import cv2
import time
import argparse
import json
import threading
import copy
import boto3
import traceback
import flask
from flask_cors import CORS
from functools import wraps

from config import Config
from algorithm.session import Session
from algorithm.streamers import get_stream_info

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2020"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Development"

config = Config()

'''
Flask App
'''
app = flask.Flask(__name__)
app.config["DEBUG"] = __debug__
is_server = False

app.s3_client = boto3.client('s3', 
    aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
    region_name=config.AWS_REGION)

if not os.path.exists(config.USER_UPLOAD_PATH_LOCAL):
    os.makedirs(config.USER_UPLOAD_PATH_LOCAL)
app.config["CORS_HEADERS"] = "Content-Type"
cors = CORS(app, resources={r"/api/*": {"origins": "*"}})

'''
API Routes
'''

def validate(lock=False, check_sid=False):
    '''
    Decorator (parameterized) to validate api callbacks

    - Handles exceptions raised inside api calls
    - Allows thread-safe access to global variables with lock
    - Checks validity of sid
    '''
    def decorate_f(func):
        @wraps(func)
        def wrap_f(*args, **kwargs):
            try:
                if lock:
                    Session.lock.acquire()
                    if check_sid:
                        if not kwargs['sid'] in Session.sessions_d:
                            if kwargs['sid'] in Session.done_urls_d:
                                Session.lock.release()
                                return "Finished"
                            else:
                                Session.lock.release()
                                return "Invalid sid"
                    result = func(*args, **kwargs)
                    Session.lock.release()
                    return result
                else:
                    return func(*args, **kwargs)
                    
            except Exception as e:
                e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
                logging.error(e_str)

                if __debug__:
                    return e_str
                else:
                    return f"Error: {e}"
        return wrap_f
    return decorate_f

@app.route("/api/v1/echo", methods=["POST"])
@validate()
def echo():
    return flask.request.data.decode("UTF-8")

@app.route('/api/v1/get_classes/<sid>', methods=['GET'])
@validate(lock=True)
def get_classes(sid):
    if sid == 'all':
        return {'classes': config.LABELS}
    elif sid in Session.sessions_d:
        if Session.sessions_d[sid].classes is None:
            return "not started"
        else:
            return {'classes': Session.sessions_d[sid].classes}
    else:
        return "invalid sid"

@app.route("/api/v1/new_session", methods=["POST"])
@validate(lock=True)
def new_session():
    email = flask.request.data.decode("UTF-8")
    
    with open(config.AUTH_EMAILS_PATH,'r') as f:
        auth_emails = json.load(f)
        if email in auth_emails:
            session = Session(user_email=email, is_server=is_server, config=config)
            logging.info(f"New session with sid: {session.sid}")
            return "OK"
        else:
            return "invalid_email"

@app.route("/api/v1/verify_sid/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def verify_sid(sid):
    session = Session.sessions_d[sid]
    if session.status == "temp":
        session.status = "verified"
        return "OK"
    else:
        return session.status

@app.route("/api/v1/get_session_status/<sid>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_session_status(sid):
    return Session.sessions_d[sid].status


@app.route("/api/v1/get_s3_file_paths/<sid>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_s3_file_paths(sid):
    s3_objects = app.s3_client.list_objects(Bucket=config.S3_BUCKET_NAME, Prefix=f'uploads/{sid}')
    s3_paths = [obj['Key'] for obj in s3_objects['Contents']]
    return {'s3_paths': s3_paths}

@app.route("/api/v1/copy_from_s3/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def copy_from_s3(sid):
    req_dict =  json.loads(flask.request.data.decode("UTF-8"))
    return Session.sessions_d[sid].copy_from_s3(
        s3_paths_d = req_dict,
        local_dir=config.USER_UPLOAD_PATH_LOCAL,
        s3_client=app.s3_client)
    # returns validity of each stream

@app.route("/api/v1/get_thumbnail_paths/<sid>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_thumbnails(sid):
    return Session.sessions_d[sid].get_thumbnail_paths(
        frames_between=int(flask.request.args.get('frames_between')), 
        num_thumbnails=int(flask.request.args.get('num_thumbnails')), 
        width=int(flask.request.args.get('width')), 
        height=int(flask.request.args.get('height')), 
        s3_client=app.s3_client)
    # returns dicts with s3_paths

@app.route("/api/v1/set_count_config/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def set_count_config(sid):
    req_dict = json.loads(flask.request.data.decode("UTF-8"))

    if Session.sessions_d[sid].status == 'running':
        return "cannot set classes & interval when session is running"
    else:
        Session.sessions_d[sid].interval_mins = req_dict['interval_mins']
        Session.sessions_d[sid].classes = req_dict['classes']
        return "OK"

@app.route("/api/v1/set_counters_config/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def set_counters_config(sid):
    streams = json.loads(flask.request.data.decode("UTF-8"))
    
    if Session.sessions_d[sid].classes is None:
        return "classes must be set before counters"
    else:
        Session.sessions_d[sid].set_counters_config(streams)
        return "OK"

@app.route("/api/v1/start/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def start(sid):
    if Session.sessions_d[sid].status == 'verified':
        threading.Thread(target=Session.sessions_d[sid].run, daemon=False).start()
        return "OK"
    else:
        return f"Error, session status: {Session.sessions_d[sid].status}"

@app.route("/api/v1/get_sheets_url/<sid>", methods=["GET"])
@validate(lock=True, check_sid=False)
def get_sheets_url(sid):
    if sid not in Session.sessions_d:
        if sid in Session.done_urls_d:
            return Session.done_urls_d[sid]
        else:
            return 'invalid sid'
    elif Session.sessions_d[sid].status == 'running':
        return {s:sensor.output.url_v.value for s,sensor in Session.sessions_d[sid].sensors_d.items()}
    else:
        return f"session is {Session.sessions_d[sid].status}"
    
@app.route('/api/v1/get_data_dict/<sid>/<info>', methods=['GET'])
@validate(lock=True, check_sid=False)
def get_data_dict(sid,info):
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

@app.route('/api/v1/get_tracking_frame/<sid>/', methods=['GET'])
@validate(lock=True, check_sid=True)
def get_tracking_frame(sid):

    status = Session.sessions_d[sid].status
    if status !='running':
        return f"session status: {status}"

    quality = int(flask.request.args.get('quality'))
    filetype = flask.request.args.get('filetype')

    response = Session.sessions_d[sid].back_stream.yield_frame(quality=quality,filetype=filetype)
    return flask.Response(response, mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == "__main__":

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
    is_server = args.is_server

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

    if is_server:

        logging.info("Starting in SERVER mode")

        # config.WH_SHOW = np.array([960,540])
        config.START_FRAME_I = 0
        config.SHOW_TRACKING = False
        config.SAVE_TRACKING_VIDEO = False
        config.SAVE_TRACKING_FRAMES = False
        config.SHOW_TRACK = True
        config.SHOW_BBOX_PREDICTED = False
        config.SHOW_DETECTIONS = True

        Session.start_clean_temp()

        if __debug__:
            app.run(host='0.0.0.0', debug=__debug__, use_reloader=False)
        else:
            while True:
                try:
                    app.run(host='0.0.0.0', debug=__debug__, use_reloader=False)
                except KeyboardInterrupt:
                    exit()
                except Exception as e:
                    e_str = f"Server crashed. Restarting: \n\n{e} \n\n{traceback.format_exc()}"
                    logging.critical(e_str)

    else:
        logging.info("Starting in LOCAL mode")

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
        #     session = Session(user_email=email, is_server=is_server, config=config)
        #     logging.info("New session created: ", session.sid)
        # else:
        #     logging.info("Email not in list")
        #     exit()

        # '''
        # 2. Verify email
        # '''
        # sid = input("Enter sid from email: ")

        # if sid in Session.sessions_d:
        #     session = Session.sessions_d[sid]
        #     if session.status == "temp":
        #         session.status = "verified"
            
        #     logging.info(sid, session.status)
        # else:
        #     logging.info('Invalid SID')
        #     exit()
        
        session = Session(user_email="abarajithan79@gmail.com", is_server=is_server, config=config)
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
        Session.sessions_d[sid].run()

        if config.SHOW_TRACKING:
            cv2.destroyAllWindows()