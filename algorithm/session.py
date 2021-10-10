__author__ = "Abarajithan G"
__copyright__ = "Copyright 2021"
__credits__ = ["Abarajithan G"]
__license__ = "GPL"
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Production"

import time
import numpy as np
import threading
import cv2
import os
from . import mail
import logging
import gc
import re
from threading import Lock, Event
from enum import Enum, auto

from .streamers import get_stream_info, stream
from .profiling import profile
from .stream import Stream
from .mail import send_email

class Session_Status(Enum):
    TEMP = auto()
    VERIFIED = auto()
    S3_UPLOADED = auto()
    S3_DOWNLOADED = auto()
    COUNTERS_SET = auto()
    RUNNING = auto()
    DONE = auto()


class Session:
    '''
    User flow:

    1. Enters email - temp_session created, email sent
    2. Verifies session_id - temp_session is_verified
    3. Upload files
    4. Move from S3 to EFS
    5. Get thumbnails
    6. Set counters
    7. Start - make session permanent, email sheet url
    8. Get sheets URL

    loop: respond with interval count, full count, back stream

    '''
    sessions_d = {}
    done_urls_d = {}
    lock = Lock()

    def __init__ (self, user_email, is_server, config, sid=None, status=Session_Status.TEMP, verify_email=True):
        '''
        Session ID is unique: 8 letter alphanumeric, 
            the current millis() in base 36, 
            broken into 4 letter groups by hyphen
        eg: KQKI-4RJB
        '''
        self.user_email = user_email
        self.time_s = time.time()

        if sid is None:
            self.sid = np.base_repr(round(self.time_s*1000),base=36)
            self.sid = '-'.join(self.sid[i:i+4] for i in range(0, len(self.sid), 4))
        else:
            self.sid = sid

        self.is_server = is_server
        self.config = config

        '''
        Send verification email
        '''
        if verify_email:
            mail.send_email_verification(sid=self.sid, user_email=self.user_email, EMAIL_ID=config.EMAIL_ID, PASSWORD=config.PASSWORD)

        self.status = status
        Session.sessions_d[self.sid] = self

        self.streams_d = {}
        self.urls_str = ""

        self.e_started = Event()
        self.filenames_dict = {}

    def copy_from_s3(self, s3_paths_d, s3_client, local_dir):
        
        is_valid_d = {}
        for stream_label, s3_path in s3_paths_d.items():
                '''
                Download each file from s3 to ec2, check if videos
                '''

                filename = s3_path.split('/')[-1]

                if not s3_path.startswith(self.config.USER_UPLOAD_PATH_S3):
                    return f"Error: s3_path should be of the form {self.config.USER_UPLOAD_PATH_S3}/<sid>"

                local_dir_sid = f"{local_dir}{self.sid}/"
                if not os.path.exists(local_dir_sid):
                    os.mkdir(local_dir_sid)
                local_path = f"{local_dir_sid}/{filename}"
                s3_client.download_file(self.config.S3_BUCKET_NAME, s3_path, local_path)

                stream_info = get_stream_info(local_path,self.config.TRACKING_FPS_APPROX)

                if stream_info is None:
                    is_valid_d[stream_label] = False
                    os.remove(local_path)
                    logging.info(f"Removed invalid video. sid:{self.sid}, stream_label:{stream_label}, s3_path:{s3_path}")
                    continue
                else:
                    is_valid_d[stream_label] = True
                    self.streams_d[stream_label] = Stream(label=stream_label, 
                                                        info=stream_info, 
                                                        user_email=self.user_email, 
                                                        sid=self.sid, 
                                                        is_server=self.is_server, 
                                                        config=self.config)
                
                self.filenames_dict[stream_label] = filename

        self.status = Session_Status.S3_DOWNLOADED
        return is_valid_d

    def get_thumbnail_paths(self, frames_between, num_thumbnails, width, height, s3_client):

        thumbnails_path_d = {}
        
        for stream_label, stream in self.streams_d.items():
            stream_path = stream.info['PATH']
            cap = cv2.VideoCapture(stream_path)
            frame_i = 0
            thumbnails_path_d[stream_label] = []

            while(cap.isOpened()):
                    ret, frame = cap.read()
                    if ret:
                            frame_i += 1
                            if not frame_i % (frames_between*(num_thumbnails + 1)):
                                    break
                            elif not frame_i % frames_between:
                                    frame = cv2.resize(frame, (width,height))
                                    local_path = f"{stream_path}_{frame_i}.jpg"
                                    cv2.imwrite(local_path,frame)

                                    s3_path = f"thumbnails/{self.sid}/{stream_label}_{frame_i}.jpg"

                                    s3_client.upload_file(local_path, self.config.S3_BUCKET_NAME, s3_path)
                                    thumbnails_path_d[stream_label] += [s3_path]
                    else:
                        break

            cap.release()
        return thumbnails_path_d
    
    @profile
    def run(self):

        '''
        Start all streams in parallel
        '''
        for stream in self.streams_d.values():
            stream.start_analyze()
            
        for stream in self.streams_d.values():
            stream.start_predict()

        for stream in self.streams_d.values():
            stream.e_started.wait()

        for label, stream in self.streams_d.items():
            self.urls_str += f"\n{label}: {stream.sensor.output.url_v.value}" 
            
        self.status = Session_Status.RUNNING
        self.e_started.set()

        filenames_str = ','.join([stream.info['FILENAME'] for stream in self.streams_d.values()])
        mail.send_email_start(
            sid=self.sid,
            user_email=self.user_email,
            filenames_str=filenames_str,
            urls_str=self.urls_str,
            EMAIL_ID=self.config.EMAIL_ID,
            PASSWORD=self.config.PASSWORD)

        '''
        Wait for all streams to complete in parallel
        '''
        for stream in self.streams_d.values():
            stream.join()
        
        '''
        Done - Cleanup
        '''
        with Session.lock:
            mail.send_email_complete(
                sid=self.sid,
                user_email=self.user_email,
                urls_str=self.urls_str,
                EMAIL_ID=self.config.EMAIL_ID,
                PASSWORD=self.config.PASSWORD)
            
            '''
            Send profiling results to dev
            '''
            if __debug__ and self.sid == "TO_START":
                path = './data/log/profile_stream_predict.txt'
                if not os.path.isfile(path):
                    logging.critical(f"Path: {path} is invalid")
                with open(path, 'r') as file:
                    lines = [next(file) for x in range(25)]
                
                text = '\n'.join(lines)
                send_email(self.config.EMAIL_ID, self.config.PASSWORD, [self.config.DEV_EMAIL], "Abrutech profiling results", text)

            Session.done_urls_d[self.sid] = {s:stream.sensor.output.url_v.value for s,stream in self.streams_d.items()}
            
            if self.is_server and not __debug__:
                ''' Delete video files when session is deleted '''
                for stream in self.streams_d.values():
                    os.remove(stream.info['PATH'])

            logging.info(f"Session completed: {self.sid}")
            Session.sessions_d.pop(self.sid)

        logging.info(Session.done_urls_d)
        gc.collect()

    @staticmethod
    def clean_temp_loop():
        while True:
            now = time.time()
            for sid in list(Session.sessions_d.keys()):

                ''' Do not remove fake sessions (ones without -) '''
                if '-' not in sid:
                    continue

                session = Session.sessions_d[sid]
                if session.status != Session_Status.RUNNING:
                    if now - session.time_s > 3*60*60: # 3 hours
                        with Session.lock:
                            Session.sessions_d.pop(sid)
                        gc.collect()
                        logging.info(f"Deleted stale session. sid:{sid}, status:{session.status}")
            time.sleep(30*60) # every 30 mins

    @staticmethod
    def start_clean_temp():
        threading.Thread(
            target=Session.clean_temp_loop,
            daemon=True
        ).start()