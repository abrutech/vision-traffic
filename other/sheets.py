import os

import gspread
import json
from gspread.utils import rowcol_to_a1 as rc2ai

SHEETS_FOLDER_ID = '1kNwsLTlujtjTQpXpLu_vnW0O29LbE9un'
SHEETS_CREDS_PATH = "../data/creds/google_sheets.json"

SESSION_ID = "ABC123"
USER_EMAIL = "abarajithan07@gmail.com"
CLASSES = ["TWL", "MCL", "PER"]
COUNTER_LABELS = ["left", "right"]
INTERVAL = 15


border = {
  "style": "SOLID",
  "width": 1,
  "color": {"red": 1., "green": 1., "blue": 1.}
}

color_header = {"red": 7/255., "green": 55/255., "blue": 99/255.}

format_header = {
  "backgroundColor": color_header,
  "borders": {"top": border, "bottom": border, "left": border, "right": border},
  "horizontalAlignment": "CENTER",
  "textFormat": {
    "foregroundColor": {"red": 1., "green": 1., "blue": 1.},
    "fontSize": 10,
    "bold": True
  }}

gc = gspread.service_account_from_dict(json.load(open(SHEETS_CREDS_PATH, "r")))
book = gc.create(f"abrutech - {USER_EMAIL} - {SESSION_ID}", SHEETS_FOLDER_ID)

gc.insert_permission(
  file_id=book.id, 
  value=None,
  perm_type='anyone', 
  role='reader', 
  notify=False, 
  email_message=None, 
  with_link=False
  )
url = book.url

print(url)

'''
Prepare Interval sheet
'''

sheet_int = book.sheet1
sheet_int.update_title(f"per-{INTERVAL}-mins")
sheet_int.resize(5,1)

avg_fields = ["Speed\n(kmph)", "Time\nHeadway (s)",	"Distance\nHeadway (m)"]
count_fields = ["Total"] + CLASSES

int_row_1 = ["Time"]
for c in COUNTER_LABELS:
  int_row_1 += [c] + [""]*(len(avg_fields)+len(count_fields)-1)

int_row_2 = [""] + (["Average"] + [""]*(len(avg_fields)-1) + ["Counts"] + [""]*(len(count_fields)-1)) * len(COUNTER_LABELS)
int_row_3 = [""] + (avg_fields + count_fields)*len(COUNTER_LABELS)

print(int_row_1)
print(int_row_2)
print(int_row_3)

sheet_int.append_rows(
  values = [int_row_1, int_row_2, int_row_3], 
  value_input_option='RAW', 
  insert_data_option=None, 
  table_range=None
  )

sheet_int.freeze(rows=3, cols=1)
sheet_int.format(f"A1:Z1000000", {"horizontalAlignment": "CENTER", "verticalAlignment": "MIDDLE"})

sheet_int.merge_cells(f"A1:{rc2ai(3,1)}", merge_type='MERGE_ALL')

for c in range(len(COUNTER_LABELS)):
  row_1_merge_width = len(avg_fields)+len(count_fields)
  row_1_merge_range = f"{rc2ai(1,2+c*row_1_merge_width)}:{rc2ai(1,2+(c+1)*row_1_merge_width-1)}"
  sheet_int.merge_cells(row_1_merge_range, merge_type='MERGE_ALL')
  
  row_2_merge_avg_start = 2 + c*(len(count_fields)+len(avg_fields))
  row_2_merge_avg_end = row_2_merge_avg_start + len(avg_fields)-1
  row_2_merge_avg_range = f"{rc2ai(2,row_2_merge_avg_start)}:{rc2ai(2,row_2_merge_avg_end)}"
  print(row_2_merge_avg_range)
  sheet_int.merge_cells(row_2_merge_avg_range, merge_type='MERGE_ALL')

  row_2_merge_count_start = row_2_merge_avg_end+1
  row_2_merge_count_end = row_2_merge_count_start + len(count_fields)-1
  row_2_merge_count_range = f"{rc2ai(2,row_2_merge_count_start)}:{rc2ai(2,row_2_merge_count_end)}"
  print(row_2_merge_count_range)
  sheet_int.merge_cells(row_2_merge_count_range, merge_type='MERGE_ALL')

sheet_int.format(f"A1:{rc2ai(3, len(int_row_3))}", format_header)



'''
Prepare Vehicle sheet
'''
sheet_vehicle = book.add_worksheet(f"per-vehicle", 5, 1, index=None)

sheet_vehicle_row_1 = [
  "timestamp",
  "frame",
  "class",
  "counter",
  "speed (km/h)",
  "time-hw (s)",
  "space-hw (s)",
  "prev-vehicle-class",
  ]

sheet_vehicle.append_rows(
  values = [sheet_vehicle_row_1], 
  value_input_option='RAW', 
  insert_data_option=None, 
  table_range=None
  )

sheet_vehicle.format(f"A1:{rc2ai(1, len(sheet_vehicle_row_1))}", format_header)
sheet_vehicle.format(f"A1:Z1000000", {"horizontalAlignment": "CENTER"})

sheet_vehicle.freeze(rows=1, cols=3)


'''
Add sample rows
'''

sample_rows_vehicles = [
  ["00:05", "21", "TWL", "right", 32.7, 2.5, 5.21, "CAR"],
  ["00:08", "30", "CAR", "left" , 15.2, 3.5, 0   , "LBU"],
  ["00:10", "35", "LBU", "right", 84.2, 2.7, 9.2 , "TWL"],
  ["00:12", "48", "MGU", "left" , 14.3, 1.7, 0   , "CAR"],
]
sheet_vehicle.append_rows(
  values = sample_rows_vehicles, 
  value_input_option='RAW', 
  insert_data_option=None, 
  table_range=None
  )

sample_rows_int = [
  ["00:15", 32.7, 2.5, 5.21,  16,4, 8,12,   82.7, 3.5, 1.21,  26,3,18,2],
  ["00:30", 15.2, 3.5, 0   ,  2 ,5, 9,13,   85.2, 3.5, 1   ,  2 ,3,19,3],
  ["00:45", 84.2, 2.7, 9.2 ,  21,6,10,14,   84.2, 3.7, 1.2 ,  21,3,10,4],
  ["00:60", 14.3, 1.7, 0   ,  35,7,11,15,   84.3, 3.7, 1   ,  25,3,11,5],
]
sheet_int.append_rows(
  values = sample_rows_int, 
  value_input_option='RAW', 
  insert_data_option=None, 
  table_range=None
  )
