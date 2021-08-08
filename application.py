import os
import shutil
import logging
import time
import json
import threading
import yaml
import boto3
import botocore
import traceback
import flask
from flask_cors import CORS
from functools import wraps
from collections import namedtuple

from algorithm.session import Session
from algorithm.streamers import get_stream_info
from algorithm.stream import Stream

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2020"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Development"

is_server = True

'''
Load config from yaml into a namedtuple instance
'''
config_dict = yaml.safe_load(open('config.yaml','r'))
Config = namedtuple('Config', config_dict.keys())
config = Config(**config_dict)

'''
Flask App
'''
application = app = flask.Flask(__name__)
app.config["DEBUG"] = __debug__
app.config["CORS_HEADERS"] = "Content-Type"
cors = CORS(app, resources={r"/api/*": {"origins": "*"}})

'''
S3
'''
s3_client_lock = threading.Lock()
s3_client = boto3.client(
    's3', 
    config=botocore.client.Config(signature_version="s3v4"),
    aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
    region_name=config.AWS_REGION,
)

if not os.path.exists(config.USER_UPLOAD_PATH_LOCAL):
    os.makedirs(config.USER_UPLOAD_PATH_LOCAL)

class CustomException(Exception):
    def __init__(self, message):
        super().__init__()
        self.message = message

    def __str__(self) -> str:
        return self.message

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
                    with Session.lock:
                        if check_sid:
                            if not kwargs['sid'] in Session.sessions_d:
                                if kwargs['sid'] in Session.done_urls_d:
                                    return "done"
                                else:
                                    raise CustomException("invalid sid")
                        result = func(*args, **kwargs)
                        return result
                else:
                    return func(*args, **kwargs)
                    
            except Exception as e:
                if isinstance(e, CustomException):
                    logging.error(f'CustomException: {e}\n')
                else:
                    e_str = f"Unhandled Exception: {e} \n{traceback.format_exc()} \n\n"
                    logging.critical(e_str)

                return str(e)

        return wrap_f
    return decorate_f


@app.route("/api/v1/echo", methods=["POST"])
@validate()
def echo():
    return flask.request.data.decode("UTF-8")


@app.route("/api/v1/get_object_graph", methods=["GET"])
@validate(lock=True)
def get_object_graph():
    debug_passcode = flask.request.data.decode("UTF-8")

    if debug_passcode == config.DEBUG_API_PASSCODE:
        return "Not implemented, cuz it's not safe"
        # return json.loads(json.dumps(Session.sessions_d, default=lambda o: getattr(o, '__dict__', str(o) if o is not config else "config")))
    else:
        return "invalid"


@app.route('/api/v1/get_classes/<sid>/<stream_label>', methods=['GET'])
@validate(lock=True)
def get_classes(sid, stream_label):

    if sid == 'all':
        return {'classes': config.LABELS}
    elif sid not in Session.sessions_d:
        raise CustomException("invalid_sid")
    
    stream_classes_d = {label: stream.classes for label,stream in Session.sessions_d[sid].streams_d.items()}

    if stream_label == 'all':
        return stream_classes_d
    elif stream_label in stream_classes_d:
        return {'classes': stream_classes_d[stream_label]}
    else:
        raise CustomException("invalid stream_id")


@app.route("/api/v1/get_signed_upload_url/<sid>/<filename>", methods=['GET'])
@validate(lock=True, check_sid=True)
def get_upload_url(sid, filename):    
    response = s3_client.generate_presigned_url(
        ClientMethod="put_object",
        Params={
            "Bucket": config.S3_BUCKET_NAME,
            "Key": f"{config.USER_UPLOAD_PATH_S3}{sid}/{filename}"
        },
        ExpiresIn=3600, 
        HttpMethod="GET",
    )

    return {
        "statusCode": 200,
        "body": response,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }

@app.route("/api/v1/get_signed_upload_url_2", methods=['POST'])
@validate()
def get_upload_url_2():    

    data =  json.loads(flask.request.data.decode("UTF-8"))
    path = f"{config.USER_UPLOAD_PATH_S3}{data['sid']}/{data['filename']}"

    print("filename: ", data['filename'])
    print("sid: ", data['sid'])
    print("path: ", path)

    response = s3_client.generate_presigned_url(
        ClientMethod="put_object",
        Params={"Bucket": config.S3_BUCKET_NAME, "Key": path},
        ExpiresIn=3600, 
        HttpMethod="PUT",
    )

    return {
        "statusCode": 200,
        "body": response,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }


@app.route("/api/v1/new_session", methods=["POST"])
@validate(lock=True)
def new_session():
    email = flask.request.data.decode("UTF-8")
    
    with open(config.AUTH_EMAILS_PATH,'r') as f:
        auth_emails = json.load(f)

        if email not in auth_emails:
            raise CustomException("invalid_email")

        session = Session(user_email=email, is_server=is_server, config=config)
        logging.info(f"\n\nNew session started with sid: {session.sid}\n\n")
        return "OK"


@app.route("/api/v1/verify_sid/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def verify_sid(sid):
    session = Session.sessions_d[sid]
    if session.status == "temp":
        if not sid == 'TEMP':
            session.status = "verified"
        return "OK"
    else:
        return session.status


@app.route("/api/v1/get_session_status/<sid>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_session_status(sid):
    return Session.sessions_d[sid].status

    
@app.route("/api/v1/get_stream_status/<sid>/<stream_label>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_stream_status(sid, stream_label):

    status_d = {label: stream.status for label, stream in Session.sessions_d[sid].streams_d.items()}

    if stream_label == 'all':
        return status_d
    elif stream_label in status_d:
        return status_d[stream_label]
    else:
        raise CustomException("invalid_stream_label")


@app.route("/api/v1/get_s3_file_paths/<sid>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_s3_file_paths(sid):
    try:
        with s3_client_lock:
            s3_objects = s3_client.list_objects(Bucket=config.S3_BUCKET_NAME, Prefix=f'uploads/{sid}')
        s3_paths = [obj['Key'] for obj in s3_objects['Contents']]
    except KeyError:
        s3_paths = []
    return {'s3_paths': s3_paths}


@app.route("/api/v1/copy_from_s3/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def copy_from_s3(sid):
    req_dict =  json.loads(flask.request.data.decode("UTF-8"))

    try:
        with s3_client_lock:
            valid_stream_d = Session.sessions_d[sid].copy_from_s3(
                s3_paths_d = req_dict,
                local_dir=config.USER_UPLOAD_PATH_LOCAL,
                s3_client=s3_client)
        return valid_stream_d
    except FileExistsError:
        raise CustomException("at least one file exists locally")


@app.route("/api/v1/get_thumbnail_paths/<sid>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_thumbnails(sid):
    with s3_client_lock:
        thumbnails_s3_paths_d = Session.sessions_d[sid].get_thumbnail_paths(
            frames_between=int(flask.request.args.get('frames_between')), 
            num_thumbnails=int(flask.request.args.get('num_thumbnails')), 
            width=int(flask.request.args.get('width')), 
            height=int(flask.request.args.get('height')), 
            s3_client=s3_client)
    return thumbnails_s3_paths_d


@app.route("/api/v1/set_streams_config/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def set_streams_config(sid):
    streams_dict = json.loads(flask.request.data.decode("UTF-8"))
    
    if Session.sessions_d[sid].status == 'running':
        raise CustomException("cannot set streams_config when session is running")
    if set(streams_dict.keys()) != set(Session.sessions_d[sid].streams_d.keys()):
        raise CustomException("stream labels don't match")

    for label, config_dict in streams_dict.items():
        Session.sessions_d[sid].streams_d[label].set_config(config_dict)
    return "OK"


@app.route("/api/v1/get_counters_dict/<sid>/<stream_label>", methods=["GET"])
@validate(lock=True, check_sid=True)
def get_counters_dict(sid, stream_label):

    stream_counters_d = {label: stream.counters_config_dict for label, stream in Session.sessions_d[sid].streams_d.items()}

    if stream_label == 'all':
        return stream_counters_d
    elif stream_label in stream_counters_d:
        return stream_counters_d[stream_label]
    else:
        raise CustomException("invalid_stream_label")


@app.route("/api/v1/update_counters_config/<sid>/<stream_label>", methods=["POST"])
@validate(lock=True, check_sid=True)
def update_counters_config(sid, stream_label):
    counters_dict = json.loads(flask.request.data.decode("UTF-8"))
    
    if Session.sessions_d[sid].status != 'running':
        raise CustomException(f"counters can be updated when session is running. But session is {Session.sessions_d[sid].status}")
    if stream_label not in Session.sessions_d[sid].streams_d:
        raise CustomException("invalid_stream_label")

    Session.sessions_d[sid].streams_d[stream_label].update_counters_config(counters_dict)
    return "OK"


@app.route("/api/v1/start/<sid>", methods=["POST"])
@validate(lock=True, check_sid=True)
def start(sid):
    if Session.sessions_d[sid].status != 'verified':
        raise CustomException(f"session not verified, but: {Session.sessions_d[sid].status}")
    if not Session.sessions_d[sid].streams_d:
        raise CustomException(f"no streams")
    for label, stream in Session.sessions_d[sid].streams_d.items():
        if not stream.sensor.COUNTERS:
            raise CustomException(f"no counters set for stream{label}")

    threading.Thread(target=Session.sessions_d[sid].run, daemon=False).start()
    return "OK"


@app.route("/api/v1/get_sheet_url/<sid>/<stream_label>", methods=["GET"])
@validate(lock=True, check_sid=False)
def get_sheet_url(sid, stream_label):

    if sid in Session.done_urls_d:
        urls_d = Session.done_urls_d[sid]
    elif sid in Session.sessions_d:
        urls_d = {s:stream.sensor.output.url_v.value for s,stream in Session.sessions_d[sid].streams_d.items()}
    else:
        raise CustomException("invalid_sid")

    if stream_label == 'all':
        return urls_d
    elif stream_label in urls_d:
        return urls_d[stream_label]
    else:
        raise CustomException("invalid stream_label")
    

@app.route('/api/v1/get_data_dict/<sid>/<stream_label>/<info>', methods=['GET'])
@validate(lock=True, check_sid=False)
def get_data_dict(sid, stream_label, info):

    if sid in Session.done_urls_d:
        return "done"

    if sid not in Session.sessions_d:
        raise CustomException('invalid_sid')

    session = Session.sessions_d[sid]
    if session.status != 'running':
        raise CustomException(f"session is not running, but: {session.status}")
    if stream_label not in session.streams_d:
        raise CustomException("invalid stream_label")
    
    stream = session.streams_d[stream_label]
    if info not in ['all_time', 'interval']:
        raise CustomException("Ask only 'all_time' or 'interval' ")

    return getattr(stream.data,info).avg


@app.route('/api/v1/get_tracking_frame/<sid>/<stream_label>', methods=['GET'])
@validate(lock=True, check_sid=True)
def get_tracking_frame(sid, stream_label):

    logging.debug("back frame requested")

    status = Session.sessions_d[sid].status
    if status !='running':
        raise CustomException(f"session is not running. but: {status}")

    filetype = flask.request.args.get('filetype')
    if filetype not in ['webp', 'jpeg']:
        raise CustomException("Ask only webp or jpeg")

    quality = 8 if 'webp' else 80
    response = Session.sessions_d[sid].streams_d[stream_label].back_stream.yield_frame(quality=quality,filetype=filetype)
    return flask.Response(response, mimetype='multipart/x-mixed-replace; boundary=frame')


if __name__ == "__main__":
    '''
    Configure Logging
    '''
    log_level_str = "DEBUG" if __debug__ else "INFO"
    log_level_num = getattr(logging, log_level_str.upper())
    log_dir = f"{config.LOG_PATH}logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    time_str = time.strftime('%Y-%m-%d--%H-%M', time.localtime(time.time()))
    logging.basicConfig(filename=f"{log_dir}/{time_str}_{log_level_str}.log",
                        level=log_level_num)
    logging.getLogger().addHandler(logging.StreamHandler())
    
    '''
    If incorrect, these settings (from yaml) can crash the server / cause incorrect behavior
    '''
    LOCAL_ONLY_CONFIG = [
        config.SHOW_TRACKING == True, 
        config.START_FRAME_I != 0,
        config.SAVE_TRACKING_VIDEO == True,
        config.SAVE_TRACKING_FRAMES == True
    ]
    if any(LOCAL_ONLY_CONFIG):
        logging.critical(f'Critical error: one of local_only_config is true: {LOCAL_ONLY_CONFIG}')
        exit()

    '''
    Cleans up sessions every few hours
    '''
    Session.start_clean_temp()

    logging.info("\n\nStarting as a server\n\n")
    
    if __debug__:
        '''
        Create fake sessions for debugging
        '''
        email = config.DEV_EMAIL
        filename = 'side_tiny.mp4'
        stream_label = 'side_tiny'
        json_path = 'data/side_tiny.json'
        

        sid = 'TEMP'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status='temp', verify_email=False)


        sid = 'VERIFIED'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status='verified', verify_email=False)


        sid = 'UPLOADED'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status='verified', verify_email=False)

        local_path = f"{config.USER_UPLOAD_PATH_LOCAL}/{sid}/"
        if os.path.exists(local_path):
            shutil.rmtree(local_path)


        sid = 'S3_COPIED'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status='verified', verify_email=False)

        local_path = f"{config.USER_UPLOAD_PATH_LOCAL}/{sid}/{filename}"
        assert os.path.isfile(local_path)
        stream_info = get_stream_info(local_path, config.TRACKING_FPS_APPROX)
        session.streams_d[stream_label] = Stream(label=stream_label, 
                                            info=stream_info, 
                                            user_email=email, 
                                            sid=sid, 
                                            is_server=is_server, 
                                            config=config)

        sid = 'TO_START'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status='verified', verify_email=False)
        session.streams_d[stream_label] = Stream(label=stream_label, 
                                            info=stream_info, 
                                            user_email=email, 
                                            sid=sid, 
                                            is_server=is_server, 
                                            config=config)
        streams_dict = json.load(open(json_path,'r'))
        session.streams_d[stream_label].set_config(streams_dict[stream_label])

    '''
    Run flask app
    '''
    app.run(debug=True)
