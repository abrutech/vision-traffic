try:
  import gspread
except ImportError:
  import os
  os.system('pip install gspread')
  import gspread

import json
from gspread.utils import rowcol_to_a1 as rc2ai
import threading
import copy
import cv2
import logging
from multiprocessing import Manager
from ctypes import c_char_p

class Output:

  border = {"style":"SOLID", "width":1, "color": {"red": 1., "green": 1., "blue": 1.}}
  color_header = {"red": 7/255., "green": 55/255., "blue": 99/255.}
  format_header = {
    "backgroundColor": color_header, "horizontalAlignment": "CENTER",
    "borders": {"top": border, "bottom": border, "left": border, "right": border},
    "textFormat": {"foregroundColor": {"red": 1., "green": 1., "blue": 1.}, "fontSize": 10, "bold": True}
    }

  def __init__(
    self,
    stream_label, 
    USER_EMAIL, 
    SESSION_ID, 
    COUNTER_LABELS,
    VEHICLE_LABELS,
    INTERVAL_FRAMES, 
    INTERVAL_MINS, 
    TRACKING_FPS, 
    config):

    self.config = config

    self.stream_label = stream_label
    self.SESSION_ID = SESSION_ID
    self.USER_EMAIL = USER_EMAIL
    self.COUNTER_LABELS = COUNTER_LABELS

    self.INTERVAL_FRAMES = INTERVAL_FRAMES
    self.INTERVAL_MINS = INTERVAL_MINS
    self.TRACKING_FPS = TRACKING_FPS
    self.save_count = 0

    '''
    GOOOGLE SHEET
    '''
    self.url_v = Manager().Value(c_char_p,"")

    self.avg_fields = ["Speed\n(kmph)", "Time\nHeadway (s)",	"Distance\nHeadway (m)"]
    self.count_fields = ["Total"] + VEHICLE_LABELS

    self.VEHICLE_ROW_BUFFER = config.VEHICLE_ROW_BUFFER
    self.vehicle_rows = []

    self.video_writer = None
    self.OUT_VIDEO_PATH = config.LOG_DIR_WINDOWS + 'out_' + self.stream_label + '.avi'
    self.OUT_VIDEO_SIZE = config.WH_SHOW

  def setup(self):
    '''
    Called from within a subprocess
      - since these objects cannot be serialzed and passed via pipes
    '''
    self.gc = gspread.service_account_from_dict(json.load(open(self.config.SHEETS_CREDS_PATH, "r")))

    self.book = self.gc.create(
      title=f"abrutech | {self.USER_EMAIL} | {self.SESSION_ID} | {self.stream_label}", 
      folder_id=self.config.SHEETS_FOLDER_ID)

    self.gc.insert_permission(
      file_id=self.book.id, 
      value=None,
      perm_type='anyone', 
      role='reader', 
      notify=False, 
      email_message=None, 
      with_link=False
      )
    self.url_v.value = self.book.url

    self.sheet_vehicle = self.make_sheet_vehicle()
    self.sheet_int = self.make_sheet_int(INTERVAL=self.INTERVAL_MINS, COUNTER_LABELS=self.COUNTER_LABELS)

    '''
    Video Writer (Debug)
    '''
    if self.config.SAVE_TRACKING_VIDEO:
        vw = cv2.VideoWriter( self.OUT_VIDEO_PATH,
                              cv2.VideoWriter_fourcc(*'XVID'),
                              self.TRACKING_FPS/2,  # fractional FPS as float
                              self.OUT_VIDEO_SIZE)  # Size
        self.video_writer = vw
        self.save_count = 0

  def make_sheet_int(self, INTERVAL, COUNTER_LABELS):
    '''
    Prepare Interval sheet
    '''

    sheet_int = self.book.sheet1
    sheet_int.update_title(f"per-{INTERVAL}-mins")
    sheet_int.resize(5,2)

    int_row_1 = ["Time"]
    for c in COUNTER_LABELS:
      int_row_1 += [c] + [""]*(len(self.avg_fields)+len(self.count_fields)-1)

    int_row_2 = [""] + (["Average"] + [""]*(len(self.avg_fields)-1) + ["Counts"] + [""]*(len(self.count_fields)-1)) * len(COUNTER_LABELS)
    int_row_3 = [""] + (self.avg_fields + self.count_fields)*len(COUNTER_LABELS)

    Output.send_rows(sheet_int, [int_row_1, int_row_2, int_row_3])

    sheet_int.freeze(rows=3, cols=1)
    sheet_int.format(f"A1:Z1000000", {"horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE"})

    sheet_int.merge_cells(f"A1:{rc2ai(3,1)}", merge_type='MERGE_ALL')

    for c in range(len(COUNTER_LABELS)):
      row_1_merge_width = len(self.avg_fields)+len(self.count_fields)
      row_1_merge_range = f"{rc2ai(1,2+c*row_1_merge_width)}:{rc2ai(1,2+(c+1)*row_1_merge_width-1)}"
      sheet_int.merge_cells(row_1_merge_range, merge_type='MERGE_ALL')
      
      row_2_merge_avg_start = 2 + c*(len(self.count_fields)+len(self.avg_fields))
      row_2_merge_avg_end = row_2_merge_avg_start + len(self.avg_fields)-1
      row_2_merge_avg_range = f"{rc2ai(2,row_2_merge_avg_start)}:{rc2ai(2,row_2_merge_avg_end)}"
      sheet_int.merge_cells(row_2_merge_avg_range, merge_type='MERGE_ALL')

      row_2_merge_count_start = row_2_merge_avg_end+1
      row_2_merge_count_end = row_2_merge_count_start + len(self.count_fields)-1
      row_2_merge_count_range = f"{rc2ai(2,row_2_merge_count_start)}:{rc2ai(2,row_2_merge_count_end)}"
      sheet_int.merge_cells(row_2_merge_count_range, merge_type='MERGE_ALL')

    sheet_int.format(f"A1:{rc2ai(3, len(int_row_3))}", Output.format_header)

    return sheet_int

  def make_sheet_vehicle(self):
    '''
    Prepare Vehicle sheet
    '''
    sheet_vehicle = self.book.add_worksheet(f"per-vehicle", 5, 1, index=None)

    sheet_vehicle_row_1 = [
      "Timestamp",
      "Frame",
      "Class",
      "Counter",
      "Speed\n(km/h)",
      "Time\nHeadway (s)",
      "Space\nHeadway (s)",
      "Prev\nVehicle",
      ]

    Output.send_rows(sheet_vehicle, [sheet_vehicle_row_1])

    sheet_vehicle.format(f"A1:{rc2ai(1, len(sheet_vehicle_row_1))}", Output.format_header)
    sheet_vehicle.format(f"A1:Z1000000", {"horizontalAlignment": "CENTER"})

    sheet_vehicle.freeze(rows=1, cols=3)

    return sheet_vehicle

  def add_vehicle_info(self, counted_info=None, flush=False):

    if counted_info is not None:
      vehicle_row = [
        counted_info['timestamp'],
        counted_info['frame_i'],
        counted_info['vehicle_class'],
        counted_info['counter'],
        counted_info['speed_kmph'],
        counted_info['time_headway_s'],
        counted_info['space_headway_m'],
        counted_info['prev_vehicle_class'],
      ]

      self.vehicle_rows += [vehicle_row]
    
      if __debug__:
        logging.info(counted_info)

    if flush or len(self.vehicle_rows) > self.VEHICLE_ROW_BUFFER:
      Output.send_rows(self.sheet_vehicle, copy.deepcopy(self.vehicle_rows))
      self.vehicle_rows = []

  def send_interval_info(self, int_info_stream_d, timestamp_str):

    if int_info_stream_d is not None:
      int_row = [timestamp_str]

      for info_d in int_info_stream_d.values(): # each counter
        int_row += [info_d['avg_speed_kmph'], info_d['avg_time_headway_s'], info_d['avg_space_headway_m']]
        int_row += [sum(info_d['counts'])] + info_d['counts']
      
      Output.send_rows(self.sheet_int,[int_row])

  @staticmethod
  def send_rows(sheet, rows):
    threading.Thread(
      target=lambda: sheet.append_rows(
                      values = rows, 
                      value_input_option='RAW', 
                      insert_data_option=None, 
                      table_range=None),
      daemon=False).start()


if __name__ == "__main__":
  
  import yaml
  from collections import namedtuple
  config_dict = yaml.safe_load(open('config_secrets.yaml','r'))
  config_dict.update(yaml.safe_load(open('config_public.yaml','r')))
  config = namedtuple('Config', config_dict.keys())(**config_dict)

  SESSION_ID = "ABC123"
  USER_EMAIL = "abarajithan07@gmail.com"
  VEHICLE_LABELS = ["TWL", "MCL", "PER"]
  COUNTER_LABELS = ["left", "right"]
  INTERVAL_MINS = 15
  INTERVAL_FRAMES = 15*60*24
  TRACKING_FPS = 24

  output = Output(
    stream_label="test.mp4",
    USER_EMAIL=USER_EMAIL,
    SESSION_ID=SESSION_ID,
    COUNTER_LABELS=COUNTER_LABELS,
    VEHICLE_LABELS=VEHICLE_LABELS,
    INTERVAL_FRAMES=INTERVAL_FRAMES, 
    INTERVAL_MINS=INTERVAL_MINS, 
    TRACKING_FPS=TRACKING_FPS, 
    config=config)

  output.setup()

  print(output.url_v.value)

  '''
  Add sample rows
  '''
  sample_rows_vehicles = [
    ["00:05", "21", "TWL", "right", 32.7, 2.5, 5.21, "CAR"],
    ["00:08", "30", "CAR", "left" , 15.2, 3.5, 0   , "LBU"],
    ["00:10", "35", "LBU", "right", 84.2, 2.7, 9.2 , "TWL"],
    ["00:12", "48", "MGU", "left" , 14.3, 1.7, 0   , "CAR"],
  ]
  output.send_rows(output.sheet_vehicle,sample_rows_vehicles)

  sample_rows_int = [
    ["00:15", 32.7, 2.5, 5.21,  16,4, 8,12,   82.7, 3.5, 1.21,  26,3,18,2],
    ["00:30", 15.2, 3.5, 0   ,  2 ,5, 9,13,   85.2, 3.5, 1   ,  2 ,3,19,3],
    ["00:45", 84.2, 2.7, 9.2 ,  21,6,10,14,   84.2, 3.7, 1.2 ,  21,3,10,4],
    ["00:60", 14.3, 1.7, 0   ,  35,7,11,15,   84.3, 3.7, 1   ,  25,3,11,5],
  ]
  output.send_rows(output.sheet_int,sample_rows_int)



