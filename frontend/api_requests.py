import requests
import json
import time
import boto3
import yaml
import os
from collections import namedtuple

config_dict = yaml.safe_load(open('config.yaml','r'))
Config = namedtuple('Config', config_dict.keys())
config = Config(**config_dict)

PUBLIC_IP_PORT = "127.0.0.1:5000" # config.EC2_IP_DEV
# PUBLIC_IP_PORT = "myenv2.eba-j3cqn4et.us-east-1.elasticbeanstalk.com"
FILE_NAME = 'side_tiny.mp4'
JSON_PATH = "./data/side_tiny.json"

'''
Test echo
'''
print("\n\nPress any key to TEST ECHO")
r = requests.post(f"http://{PUBLIC_IP_PORT}/api/v1/echo", data="Echo back!")
print(r.text)


'''
Get ALL CLASSES
'''
print("\n\nPress any key to GET ALL CLASSES")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_classes/all/all")
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)


'''
1. Create Session with email
'''
print("\n\n1. Press any key to CREATE SESSION")
email = config.DEV_EMAIL
print(f"Your email (from config.yaml): {email} will be used")
r = requests.post(f"http://{PUBLIC_IP_PORT}/api/v1/new_session", data=email)
print(f"Email:{email}, Result:{r.text}. Not verified yet")


'''
2. Verify Session ID
'''
verify_result = ''
while verify_result != "OK":
  sid = input("\n\n2. Input sid from email: ")
  r = requests.post(f"http://{PUBLIC_IP_PORT}/api/v1/verify_sid/{sid}")
  verify_result = r.text
  print(verify_result)

'''
Get pre-signed url for uppy upload
'''
print(f"\n\n Press any key to get presigned url for: {sid}, {FILE_NAME}")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_signed_upload_url/{sid}/{FILE_NAME}")
print('Received: ', r.json())


'''
3. Upload file
'''
FILE_PATH_LOCAL = f"./data/video_input/{FILE_NAME}"
FILE_PATH_S3 = f"uploads/{sid}/{FILE_NAME}"

print("\n\n3. Press any key to UPLOAD FILE (mimics uppy)")
s3_client = boto3.client('s3', 
    aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
    region_name=config.AWS_REGION)
s3_client.upload_file(FILE_PATH_LOCAL, config.S3_BUCKET_NAME, FILE_PATH_S3)
print(f"Uploaded to S3: {FILE_PATH_LOCAL} -> {FILE_PATH_S3}")


'''
Get paths of all files in s3 (of this user)
'''
print(f"\n\n Press any key to get all s3 file paths of {sid}")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_s3_file_paths/{sid}")
print(r.text)


'''
4. Copy from S3->EC2
'''
print("\n\n4. Press any key to COPY FILES FROM S3->EC2")
send_dict = {'side_tiny':FILE_PATH_S3}
print("Sending: ", send_dict)
r = requests.post(f"http://{PUBLIC_IP_PORT}/api/v1/copy_from_s3/{sid}", json=send_dict)
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)


'''
5. Get thumbnail paths
'''
print("\n\n5. Press any key to GET THUMBNAILS")

print("Sending: ", send_dict)
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_thumbnail_paths/{sid}?height={384}&width={640}&num_thumbnails={10}&frames_between={10}&")
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)


'''
7. Send streams config (counters)
'''
print("\n\n7. Press any key to SET STREAMS CONFIG")
streams_dict = json.load(open(JSON_PATH, "r"))
d = streams_dict
print("Sending: ", d)
r = requests.post(f"http://{PUBLIC_IP_PORT}/api/v1/set_streams_config/{sid}", json=d)
print("Received: ", r.text)


'''
8. Start Algorithm
'''
print("\n\n8. Press any key to START ALGORITHM")
r = requests.post(f"http://{PUBLIC_IP_PORT}/api/v1/start/{sid}")
print(r.text)


'''
Wait for session to start running
'''
print("\n\nWaiting for session to start running")
while True:
  time.sleep(1)
  r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_session_status/{sid}")
  if r.text == 'running':
    print("Session is running")
    break


'''
Get Back Stream (anytime)
'''
stream_label = 'side_tiny'
html = f'<html><body><img src="http://{PUBLIC_IP_PORT}/api/v1/get_tracking_frame/{sid}/{stream_label}?filetype=webp"></body></html>'
with open("frontend/back_stream.html", "w") as f:
  f.write(html)
print("\n\nOpen frontend/back_stream.html to see the stream")
os.system(f"start chrome {os.getcwd()}/frontend/back_stream.html")


'''
Get Counting Classes of All streams (Anytime after starting)
'''
print("\n\nPress any key to GET CLASSES of all streams")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_classes/{sid}/all")
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)


'''
Get Counting Classes of one streams (Anytime)
'''
print("\n\nPress any key to GET CLASSES of one stream")
stream_label = 'side_tiny'
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_classes/{sid}/{stream_label}")
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)

'''
Get Counters_dict of All streams (Anytime after starting)
'''
print("\n\nPress any key to GET COUNTERS_DICT of all streams")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_counters_dict/{sid}/all")
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)


'''
Get Counters_dict of one stream (Anytime)
'''
print("\n\nPress any key to GET COUNTERS_DICT of one stream")
stream_label = 'side_tiny'
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_counters_dict/{sid}/{stream_label}")
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)


'''
Change Counters (Anytime) 
'''
print("\n\n7. Press any key to CHANGE COUNTERS CONFIG")
streams_list = json.load(open(JSON_PATH, "r"))
stream_label = 'side_tiny'
counters_dict = streams_list[stream_label]['counters']
print("Sending: ", counters_dict)
r = requests.post(f"http://{PUBLIC_IP_PORT}/api/v1/update_counters_config/{sid}/{stream_label}", json=counters_dict)
print("Received: ", r.text)


'''
Get SHEETS URL (Anytime)
'''
print("\n\n9. Press any key to GET SHEETS URL")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_sheet_url/{sid}/{stream_label}")
print(r.text)


'''
Get ALL STREAMS STATUS (Anytime)
'''
print("\n\n9. Press any key to GET ALL STREAMS STATUS")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_stream_status/{sid}/all")
print(r.text)

'''
Get STREAM STATUS (Anytime)
'''
print("\n\n9. Press any key to GET ONE STREAM STATUS")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_stream_status/{sid}/{stream_label}")
print(r.text)


'''
Get counts (Anytime)
'''
input("\n\n10. Press any key to START GETTING COUNTS")
while r.text != 'done':
  time.sleep(1)

  stream_label = 'side_tiny'
  for text in ["all_time", "interval"]:
    r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_data_dict/{sid}/{stream_label}/{text}")
    try:
      print(text, r.json())
    except:
      print(text, r.text)

time.sleep(5)


'''
Inspect status of finished session (or anytime) 
'''
input("\n\nPress any key to CHECK STATUS")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_session_status/{sid}")
print(r.text)


'''
Get SHEETS URL of finished session
'''
input("\n\nPress any key to GET SHEET URL")
r = requests.get(f"http://{PUBLIC_IP_PORT}/api/v1/get_sheet_url/{sid}/{stream_label}")
print(r.text)