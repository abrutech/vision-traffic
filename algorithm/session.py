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
import pprint
import copy
import traceback
import gc
from multiprocessing import Process, Pipe, Event, Manager, Value
from ctypes import c_char_p
from threading import Lock

from .sensor import Sensor
from .streamers import get_stream_info, stream_predict_wrapper
from .output import Output
from .profiling import profile
from .out_data import Data_Dict, Back_Stream

class Session:
  '''
  User flow:

  1. Enters email - temp_session created, email sent
  2. Verifies session_id - temp_session is_verified
  3. Upload files
  4. Move from S3 to EFS
  5. Get thumbnails
  6. Set classes, interval
  7. Set counters
  8. Start - make session permanent, email sheet url
  9. Get sheets URL

  loop: respond with interval count, full count, back stream

  '''
  sessions_d = {}
  done_urls_d = {}
  lock = Lock()

  def __init__ (self, user_email, is_server, config):
    '''
    Session ID is unique: 8 letter alphanumeric, 
      the current millis() in base 36, 
      broken into 4 letter groups by hyphen
    eg: KQKI-4RJB
    '''
    self.user_email = user_email
    self.time_s = time.time()
    self.sid = np.base_repr(round(self.time_s*1000),base=36)
    self.sid = '-'.join(self.sid[i:i+4] for i in range(0, len(self.sid), 4))

    self.is_server = is_server
    self.config = config

    '''
    Send verification email
    '''
    mail.send_email_verification(sid=self.sid, user_email=self.user_email, EMAIL_ID=config.EMAIL_ID, PASSWORD=config.PASSWORD)

    self.status = "temp" # temp, verified, running
    Session.sessions_d[self.sid] = self

    self.stream_info_d = {}
    self.classes = None
    self.classes_i = None
    self.interval_mins = None

    self.sensors_d = {}
    self.cnn = None
    
    self.back_stream = Back_Stream()
    
    self.e_counters_valid = Event()
    self.out_counters, self.in_counters = Pipe(duplex=False)
    self.visual_out = {'frame':None, 'bboxes':None, 'tracks':None, 'counters':None, 'stream_label':None, 'video_writer': None, 'config' : None }


  def copy_from_s3(self, s3_paths_d, s3_client, local_dir):
    
    is_valid_d = {}
    for stream_name, s3_path in s3_paths_d.items():
        '''
        Download each file from s3 to ec2, check if videos
        '''

        filename = s3_path.split('/')[-1]

        if not s3_path.startswith(self.config.USER_UPLOAD_PATH_S3):
          return f"Error: s3_path should be of the form {self.config.USER_UPLOAD_PATH_S3}/<sid>"

        local_path = local_dir + self.sid + filename
        s3_client.download_file(self.config.S3_BUCKET_NAME, s3_path, local_path)

        stream_info = get_stream_info(local_path,self.config.TRACKING_FPS_APPROX)

        if stream_info is None:
          is_valid_d[stream_name] = False
          os.remove(local_path)
          logging.info(f"Removed invalid video. sid:{self.sid}, stream_name:{stream_name}, s3_path:{s3_path}")
          continue
        else:
          is_valid_d[stream_name] = True
          self.stream_info_d[stream_name] = stream_info
          
    return is_valid_d

  def get_thumbnail_paths(self, frames_between, num_thumbnails, width, height, s3_client):

    thumbnails_path_d = {}
    
    for stream_name, stream_info in self.stream_info_d.items():
      stream_path = stream_info['PATH']
      cap = cv2.VideoCapture(stream_path)
      frame_i = 0
      thumbnails_path_d[stream_name] = []

      while(cap.isOpened()):
          ret, frame = cap.read()
          if ret:
              frame_i += 1
              if not frame_i % (frames_between*num_thumbnails):
                  break
              elif not frame_i % frames_between:
                  frame = cv2.resize(frame, (width,height))
                  local_path = f"{stream_path}_{frame_i}.jpg"
                  cv2.imwrite(local_path,frame)

                  s3_path = f"thumbnails/{self.sid}/{stream_name}_{frame_i}.jpg"

                  s3_client.upload_file(local_path, self.config.S3_BUCKET_NAME, s3_path)
                  thumbnails_path_d[stream_name] += [s3_path]
      cap.release()
    return thumbnails_path_d

  def set_counters_config(self, counters_config):

    if not self.sensors_d:
      
      ''' Classes should be set before counters '''
      self.classes_i = [i for i, label in enumerate(self.config.LABELS) if label in self.classes]

      for c in counters_config:
        stream_label = c['label']
        counters_dicts = c['counters']

        stream_info = self.stream_info_d[stream_label]

        url_manager = Manager()

        output = Output(stream_label= stream_label,
                        url_v = url_manager.Value(c_char_p,""),
                        USER_EMAIL= self.user_email,
                        SESSION_ID= self.sid,
                        COUNTER_LABELS= [c['label'] for c in counters_dicts],
                        VEHICLE_LABELS= self.classes,
                        INTERVAL_FRAMES= stream_info['VIDEO_FPS'] * self.interval_mins * 60,
                        INTERVAL_MINS= self.interval_mins,
                        TRACKING_FPS= stream_info['TRACKING_FPS'],
                        config=self.config)

        self.sensors_d[stream_label] = Sensor(counters_dicts = counters_dicts,
                                              output=output,
                                              classes_i=self.classes_i,
                                              COUNTER_FRAMES=stream_info['COUNTER_FRAMES'],
                                              VIDEO_FPS=stream_info['VIDEO_FPS'],
                                              config=self.config)
      
      self.labels_sc = {s:[counter.label for counter in self.sensors_d[s].COUNTERS] for s in self.stream_info_d.keys()}
      self.e_counters_valid.set()

      return 'OK'
    
    else:
      try:
        for c in counters_config:
          stream_label = c['label']
          counters_dicts = c['counters']
          if set([cd['label'] for cd in counters_dicts]) != set([counter.label for counter in self.sensors_d[stream_label].COUNTERS]):
            return "Error: Can only update the points & speed distance"
        
        self.in_counters.send(counters_config)
        self.e_counters_valid.clear()
        self.e_counters_valid.wait()
        return "OK"
        
      except Exception as e:
        e_str = f"Error: \n\n{e} \n\n{traceback.format_exc()}"
        logging.critical(e_str)
        return e_str
  
  @profile
  def run(self):

    info_frame = Data_Dict(labels_sc=self.labels_sc, class_labels=self.classes)
    self.info_interval = Data_Dict(labels_sc=self.labels_sc, class_labels=self.classes)
    self.info_all_time = Data_Dict(labels_sc=self.labels_sc, class_labels=self.classes)

    e_done_output_setup = Event()
    
    '''
    Start the subprocess
    '''
    out_bboxes, in_bboxes = Pipe(duplex=False)

    p_predict = Process(
      target=stream_predict_wrapper,
      kwargs= {
        'stream_info_d': self.stream_info_d, 
        'config': self.config, 
        'in_bboxes': in_bboxes, 
        'back_stream': self.back_stream
        })
    p_predict.start()

    p_analyze = Process(
      target=analyze_wrapper, 
      kwargs={
        'sensors_d': self.sensors_d, 
        'out_bboxes': out_bboxes, 
        'info_frame': info_frame, 
        'info_interval': self.info_interval, 
        'info_all_time': self.info_all_time, 
        'back_stream': self.back_stream, 
        'e_counters_valid': self.e_counters_valid, 
        'e_done_output_setup': e_done_output_setup,
        'out_counters': self.out_counters, 
        'is_server': self.is_server,
        'config': self.config
        })
    p_analyze.start()

    '''
    Wait for output setup, to capture URLs
    '''
    e_done_output_setup.wait()
    filenames_str = ','.join([info['FILENAME'] for info in self.stream_info_d.values()])
    self.urls_str = ""
    for s, sensor in self.sensors_d.items():
      self.urls_str += f"\n{s}: {sensor.output.url_v.value}" 

    mail.send_email_start(
      sid=self.sid,
      user_email=self.user_email,
      filenames_str=filenames_str,
      urls_str=self.urls_str,
      EMAIL_ID=self.config.EMAIL_ID,
      PASSWORD=self.config.PASSWORD)

    self.status = "running"

    p_predict.join()
    p_analyze.join()
    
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

      Session.done_urls_d[self.sid] = {s:sensor.output.url_v.value for s,sensor in self.sensors_d.items()}
      
      if self.is_server:
        ''' Delete video files when session is deleted '''
        for info in self.stream_info_d.values():
          os.remove(info['PATH'])

      logging.info(f"Session completed: {self.sid}")
      Session.sessions_d.pop(self.sid)

    logging.info(Session.done_urls_d)
    gc.collect()

  @staticmethod
  def clean_temp_loop():
    while True:
      now = time.time()
      for sid, session in Session.sessions_d.items():
        if session.status != "running":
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

def analyze_wrapper(*args, **kwargs):
    analyze(*args, **kwargs)

@profile
def analyze(
  sensors_d, 
  out_bboxes, 
  info_frame, 
  info_interval, 
  info_all_time, 
  back_stream, 
  e_counters_valid, 
  e_done_output_setup,
  out_counters, 
  is_server,
  config
  ):

  '''
  Setup output
    - Google sheets & videowriter cannot be serialized and passed into process
    - Hence, need to create them inside the process
  '''
  for sensor in sensors_d.values():
    sensor.output.setup()
  e_done_output_setup.set()

  while True:
    recv = out_bboxes.recv()

    if recv is None:
      break
    else:
      s, frame_i, bboxes = recv

    '''
    Update counters if needed
    '''
    if not e_counters_valid.is_set():
      counters_config = out_counters.recv()
      for c in counters_config:
        stream_label = c['label']
        counters_dicts = c['counters']
        sensors_d[stream_label].update_counters(counters_dicts)
      e_counters_valid.set()
    
    sensors_d[s].tracker.track(bboxes=bboxes)
    info_frame.reset_d()

    with info_frame.lock:
      sensors_d[s].measure(acc_dict=info_frame._d[s], frame_i=frame_i)

    '''
    Accumulate counts
    '''
    if not frame_i % sensors_d[s].output.INTERVAL_FRAMES:
      sensors_d[s].output.send_interval_info(info_interval.avg[s], sensors_d[s].timestamp_str)
      info_interval.d[s] = copy.deepcopy(info_interval.sum_template[s])

    info_all_time += info_frame
    info_interval += info_frame  

    if __debug__ and not is_server:
      back_stream.request_frame()

    '''
    Prepare visual frame if needed
    '''
    back_stream.draw_if_needed(
      bboxes=bboxes,
      tracks=sensors_d[s].tracker.tracks,
      counters=sensors_d[s].COUNTERS,
      config=config
      )

    if __debug__ and not is_server:
      frame = back_stream.processed_out.recv()
      if config.SAVE_TRACKING_VIDEO and frame is not None:
        sensors_d[s].output.video_writer.write(frame)
        sensors_d[s].output.save_count += 1

    if __debug__:
      pprint.pprint(info_all_time.zeroless)
  
  '''
  Cleanup
  '''
  for stream_label, sensor in sensors_d.items():
    sensor.output.add_vehicle_info(flush=True)
    sensor.output.send_interval_info(info_interval.avg[stream_label], sensor.timestamp_str)