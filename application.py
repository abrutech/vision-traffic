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
from functools import wraps
from collections import namedtuple
from typing import Dict
import platform

import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware

from algorithm.session import Session, Session_Status
from algorithm.streamers import get_stream_info
from algorithm.stream import Stream, Stream_Config
# logging.basicConfig(filename='/var/log/web.stdout.log', level=logging.DEBUG)

from glob import glob
import cv2
import requests
import base64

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
application = app = FastAPI(debug=__debug__)
app.add_middleware(
    CORSMiddleware,
    allow_origins="*",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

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
    def __init__(self, message: str) -> None:
        super().__init__()
        self.message = message

    def __str__(self) -> str:
        return self.message

'''
API Routes
'''

def validate(lock: bool = False, check_sid: bool = False):
    '''
    Decorator (parameterized) to validate api callbacks

    - Handles exceptions raised inside api calls
    - Allows thread-safe access to global variables with lock
    - Checks validity of sid
    '''

    def decorate_f(func):
        @wraps(func)
        async def wrap_f(*args, **kwargs):

            log_txt = '------------------------Callback:' + func.__name__
            logging.critical(log_txt)
            log_txt = 'Process id: ' + str(os.getpid())
            logging.critical(log_txt)

            log_txt = 'Without lock: ' + str(Session.sessions_d.keys())

            logging.critical(log_txt)
            with Session.lock:
                log_txt = 'With lock: ' + str(Session.sessions_d.keys())
                logging.critical(log_txt)
            

            try:
                '''
                Validate sid
                '''
                if check_sid:
                    with Session.lock:
                        if not kwargs['sid'] in Session.sessions_d:
                            if kwargs['sid'] in Session.done_urls_d:
                                return Response(Session_Status.DONE.name)
                            else:
                                raise CustomException("invalid sid")
                                
                '''
                Execute with lock (optionally)
                '''
                if lock:
                    with Session.lock:
                        return await func(*args, **kwargs)
                else:
                    return await func(*args, **kwargs)
                    
            except Exception as e:
                if isinstance(e, CustomException):
                    logging.error(f'CustomException: {e}\n')
                else:
                    e_str = f"Unhandled Exception: {e} \n{traceback.format_exc()} \n\n"
                    logging.critical(e_str)

                return Response(str(e))

        return wrap_f
    return decorate_f


@app.post("/api/v1/echo/")
@validate()
async def echo(request: Request):
    body = await request.body()
    return Response(body)

@app.post("/api/v1/lambda_time/")
@validate()
async def echo():
    IP_PORT = '18sw4k3a8k.execute-api.us-east-1.amazonaws.com'

    input_path = 'cnn/test_data/input/*'
    output_dir = 'cnn/test_data/output/'

    config_dict = yaml.safe_load(open('config.yaml','r'))
    config = namedtuple('Config', config_dict.keys())(**config_dict)

    output = ''
    total_time = 0
    paths = glob(input_path)

    for image_path in paths:

        time_start = time.time()

        image = cv2.imread(image_path)
        logging.info(f'read time: {(time.time()-time_start)*1000:.0f} ms\n')
        image = cv2.resize(image,(config.CNN_W_IN,config.CNN_H_IN))
        logging.info(f'resize time: {(time.time()-time_start)*1000:.0f} ms\n')
        image_cnn = cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
        logging.info(f'color time: {(time.time()-time_start)*1000:.0f} ms\n')
        im_bytes = image_cnn.tobytes()
        logging.info(f'encode time: {(time.time()-time_start)*1000:.0f} ms\n')
        img_str = base64.b64encode(im_bytes).decode()
        logging.info(f'stringify time: {(time.time()-time_start)*1000:.0f} ms\n')
        req = {'image': img_str}

        resp = requests.post(
            url=f'https://{IP_PORT}/inference', 
            json=req)

        time_prediction = time.time()-time_start
        total_time += time_prediction
        output += f'time for request: {time_prediction*1000:.0f} ms\n'

    output += f'average time for request: {total_time/(len(paths) if len(paths) > 0 else 1):.0f} ms\n' 

    return output

@app.post("/")
@validate()
async def home():
    return 'Nothing to see here. Please use API!'


@app.get('/api/v1/get_classes/{sid}/{stream_label}')
@validate(lock=True)
async def get_classes(sid: str, stream_label: str):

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


@app.get("/api/v1/get_signed_upload_url/{sid}/{filename}")
@validate(lock=True, check_sid=True)
async def get_upload_url(sid: str, filename: str):    
    content = s3_client.generate_presigned_url(
        ClientMethod="put_object",
        Params={
            "Bucket": config.S3_BUCKET_NAME,
            "Key": f"{config.USER_UPLOAD_PATH_S3}{sid}/{filename}"
        },
        ExpiresIn=3600, 
        HttpMethod="PUT",
    )

    return {
        "statusCode": 200,
        "body": content,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
        },
    }


@app.post("/api/v1/new_session")
@validate(lock=True)
async def new_session(request: Request):
    body = await request.body()
    email = body.decode('utf-8')
    
    with open(config.AUTH_EMAILS_PATH,'r') as f:
        auth_emails = json.load(f)

        if email not in auth_emails:
            raise CustomException("invalid_email")

        session = Session(user_email=email, is_server=is_server, config=config)
        logging.info(f"\n\nNew session started with sid: {session.sid}\n\n")
        return Response("OK")


@app.post("/api/v1/verify_sid/{sid}")
@validate(lock=True, check_sid=True)
async def verify_sid(sid: str):
    session = Session.sessions_d[sid]
    if session.status == Session_Status.TEMP:
        if sid == 'TEMP':
            return Response(Session_Status.VERIFIED.name)
        session.status = Session_Status.VERIFIED
    return Response(session.status.name)


@app.get("/api/v1/get_session_status/{sid}")
@validate(lock=True, check_sid=True)
async def get_session_status(sid: str):
    return Response(Session.sessions_d[sid].status.name)

    
@app.get("/api/v1/get_stream_status/{sid}/{stream_label}")
@validate(lock=True, check_sid=True)
async def get_stream_status(sid: str, stream_label: str):

    status_d = {label: stream.status.name for label, stream in Session.sessions_d[sid].streams_d.items()}

    if stream_label == 'all':
        return status_d
    elif stream_label in status_d:
        return Response(status_d[stream_label])
    else:
        raise CustomException("invalid_stream_label")


@app.get("/api/v1/get_s3_file_paths/{sid}")
@validate(lock=True, check_sid=True)
async def get_s3_file_paths(sid: str):
    try:
        with s3_client_lock:
            s3_objects = s3_client.list_objects(Bucket=config.S3_BUCKET_NAME, Prefix=f'uploads/{sid}')
        s3_paths = [obj['Key'] for obj in s3_objects['Contents']]
    except KeyError:
        s3_paths = []
    return {'s3_paths': s3_paths}


@app.post("/api/v1/set_session_status_uploaded/{sid}")
@validate(lock=True, check_sid=True)
async def copy_from_s3(sid: str):
    Session.sessions_d[sid].status = Session_Status.S3_UPLOADED
    return Response("OK")


@app.post("/api/v1/copy_from_s3/{sid}")
@validate(lock=True, check_sid=True)
async def copy_from_s3(sid: str, request: Request):
    
    req_dict = await request.json()

    try:
        with s3_client_lock:
            valid_stream_d = Session.sessions_d[sid].copy_from_s3(
                s3_paths_d = req_dict,
                local_dir=config.USER_UPLOAD_PATH_LOCAL,
                s3_client=s3_client)
        return valid_stream_d
    except FileExistsError:
        raise CustomException("at least one file exists locally")


@app.get("/api/v1/get_thumbnail_paths/{sid}")
@validate(lock=True, check_sid=True)
async def get_thumbnails(sid: str, frames_between: int, num_thumbnails: int, width: int, height: int):
    with s3_client_lock:
        thumbnails_s3_paths_d = Session.sessions_d[sid].get_thumbnail_paths(
            frames_between=frames_between, 
            num_thumbnails=num_thumbnails, 
            width=width, 
            height=height, 
            s3_client=s3_client)
    return thumbnails_s3_paths_d


@app.post("/api/v1/set_streams_config/{sid}")
@validate(lock=True, check_sid=True)
async def set_streams_config(sid: str, streams_dict: Dict[str, Stream_Config]):

    session = Session.sessions_d[sid]
    
    if session.status == Session_Status.RUNNING:
        raise CustomException("cannot set streams_config when session is running")
    if set(streams_dict.keys()) != set(session.streams_d.keys()):
        raise CustomException("stream labels don't match")

    for label, config_dict in streams_dict.items():
        session.streams_d[label].set_config(config_dict)

    session.status = Session_Status.COUNTERS_SET

    return Response("OK")


@app.get("/api/v1/get_counters_dict/{sid}/{stream_label}")
@validate(lock=True, check_sid=True)
async def get_counters_dict(sid: str, stream_label: str):

    stream_counters_d = {label: stream.counters_config_dict for label, stream in Session.sessions_d[sid].streams_d.items()}

    if stream_label == 'all':
        return stream_counters_d
    elif stream_label in stream_counters_d:
        return stream_counters_d[stream_label]
    else:
        raise CustomException("invalid_stream_label")


@app.post("/api/v1/start/{sid}")
@validate(check_sid=True)
async def start(sid: str):

    with Session.lock:
        session = Session.sessions_d[sid]

    if session.status != Session_Status.COUNTERS_SET:
        raise CustomException(f"Error: counters not set")

    threading.Thread(target=session.run, daemon=False).start()
    session.e_started.wait()
    return Response("OK")


@app.get("/api/v1/get_sheet_url/{sid}/{stream_label}")
@validate(lock=True, check_sid=False)
async def get_sheet_url(sid: str, stream_label: str):

    if sid in Session.done_urls_d:
        urls_d = Session.done_urls_d[sid]
    elif sid in Session.sessions_d:
        urls_d = {s:stream.sensor.output.url_v.value for s,stream in Session.sessions_d[sid].streams_d.items()}
    else:
        raise CustomException("invalid_sid")

    if stream_label == 'all':
        return urls_d
    elif stream_label in urls_d:
        return Response(urls_d[stream_label])
    else:
        raise CustomException("invalid stream_label")
    

@app.get('/api/v1/get_data_dict/{sid}/{stream_label}/{info}')
@validate(lock=True, check_sid=False)
async def get_data_dict(sid: str, stream_label: str, info: str):

    if sid in Session.done_urls_d:
        return Response(Session_Status.DONE.name)

    if sid not in Session.sessions_d:
        raise CustomException('invalid_sid')

    session = Session.sessions_d[sid]
    if session.status != Session_Status.RUNNING:
        raise CustomException(f"session is not running, but: {session.status.name}")
    if stream_label not in session.streams_d:
        raise CustomException("invalid stream_label")
    
    stream = session.streams_d[stream_label]
    if info not in ['all_time', 'interval']:
        raise CustomException("Ask only 'all_time' or 'interval' ")

    return getattr(stream.data,info).avg


@app.get('/api/v1/get_tracking_frame/{sid}/{stream_label}')
@validate()
async def get_tracking_frame(sid: str, stream_label: str, filetype: str):

    logging.debug("back frame requested")

    with Session.lock:
        if sid not in Session.sessions_d:
            raise CustomException('invalid_sid')
        session = Session.sessions_d[sid]

    if session.status != Session_Status.RUNNING:
        raise CustomException(f"session is not running. but: {session.status.name}")
    if stream_label not in session.streams_d:
        raise CustomException("invalid stream_label")
    if filetype not in ['webp', 'jpeg']:
        raise CustomException("Ask only webp or jpeg")

    quality = config.BACK_STREAM_QUALITY[filetype]
    back_stream = session.streams_d[stream_label].back_stream

    return StreamingResponse(
        content= back_stream.yield_frame(quality=quality, filetype=filetype), 
        media_type="multipart/x-mixed-replace;boundary=frame")


if __name__ == "__main__":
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
    Configure Logging
    '''
    time_str = time.strftime('%Y-%m-%d--%H-%M', time.localtime(time.time()))

    if platform.system() == 'Windows':
        log_dir = f"{config.LOG_DIR_WINDOWS}logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        LOG_FILE_PATH = f"{config.LOG_DIR_WINDOWS}logs/{time_str}.log"
    else:
        LOG_FILE_PATH = config.LOG_PATH_WEB

    # log_level = logging.DEBUG if __debug__ else logging.INFO

    # logger = logging.getLogger()
    # handler = logging.StreamHandler()
    # formatter = logging.Formatter('%(levelname)s - %(asctime)s - %(name)s - %(message)s')
    # handler.setFormatter(formatter)
    # logger.addHandler(handler)
    

    '''
    Cleans up sessions every few hours
    '''
    Session.start_clean_temp()

    logging.info(f"\n\nStarting server. Logging to {LOG_FILE_PATH}\n\n")
    
    if __debug__:
        '''
        Create fake sessions for debugging
        '''
        email = config.DEV_EMAIL
        filename = 'side_tiny.mp4'
        stream_label = 'side_tiny'
        json_path = 'data/side_tiny.json'
        

        sid = 'TEMP'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status=Session_Status.TEMP, verify_email=False)


        sid = 'VERIFIED'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status=Session_Status.VERIFIED, verify_email=False)


        sid = 'S3_UPLOADED'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status=Session_Status.S3_UPLOADED, verify_email=False)

        local_path = f"{config.USER_UPLOAD_PATH_LOCAL}/{sid}/"
        if os.path.exists(local_path):
            shutil.rmtree(local_path)


        sid = 'S3_DOWNLOADED'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status=Session_Status.S3_DOWNLOADED, verify_email=False)

        local_path = f"{config.USER_UPLOAD_PATH_LOCAL}/{sid}/{filename}"
        assert os.path.isfile(local_path)
        stream_info = get_stream_info(local_path, config.TRACKING_FPS_APPROX)
        session.streams_d[stream_label] = Stream(label=stream_label, 
                                            info=stream_info, 
                                            user_email=email, 
                                            sid=sid, 
                                            is_server=is_server, 
                                            config=config)

        sid = 'COUNTERS_SET'
        session = Session(user_email=email, is_server=is_server, config=config, sid=sid, status=Session_Status.COUNTERS_SET, verify_email=False)
        session.streams_d[stream_label] = Stream(label=stream_label, 
                                            info=stream_info, 
                                            user_email=email, 
                                            sid=sid, 
                                            is_server=is_server, 
                                            config=config)
        streams_dict = json.load(open(json_path,'r'))
        session.streams_d[stream_label].set_config(Stream_Config(**streams_dict[stream_label]))

    '''
    Run app
    '''
    uvicorn.run("application:application")
