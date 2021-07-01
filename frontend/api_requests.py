import requests
import json
import time
import boto3
from .. import config

PUBLIC_IP = "18.181.83.10"
# PUBLIC_IP = "120.0.0.1"
filename = 'side_tiny.mp4'

'''
Test echo
'''
input("Press any key to TEST ECHO")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/echo", data="Echo back!")
print(r.text)

'''
Get Classes- ALL
'''
input("Press any key to GET CLASSES")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_classes", data="all")
print(r.json())

'''
1. Create Session with email
'''
input("1. Press any key to CREATE SESSION")
email = 'abarajithan07@gmail.com'
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/new_session", data=email)
sid = r.text
print(f"Email:{email}, Session_id:{sid}. Not verified yet")

'''
2. Verify Session ID
'''
sid = input("2. Input sid from email: ")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/verify_sid", data=sid)
print(r.text)

'''
3. Upload file
'''
input("3. Press any key to UPLOAD FILE (mimics uppy)")
config = config.Config()
s3_client = boto3.client('s3', 
    aws_access_key_id=config.AWS_ACCESS_KEY_ID, 
    aws_secret_access_key=config.AWS_SECRET_ACCESS_KEY, 
    region_name=config.AWS_REGION)
local_path = "data/video_input/side_tiny.mp4"
s3_path = f"uploads/{sid}/side_tiny.mp4"
s3_client.upload_file(local_path, "abrutechtest", s3_path)
print(f"Uploaded to S3: {local_path}->{s3_path}")

'''
4. Copy from S3->EC2
'''
input("4. Press any key to COPY FILES FROM S3->EC2")
send_dict = {
  'sid':sid, 
  's3_paths':{'side_tiny':s3_path} # dict <stream_label: s3_path>}
}
print("Sending: ", send_dict)
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/copy_from_s3", json=send_dict)
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)

'''
5. Get thumbnail paths
'''
input("5. Press any key to GET THUMBNAILS")
send_dict = {
  'sid': sid,
  'height':384, 
  'width':640, 
  'num_thumbnails':10,
  'frames_between':10
  } 

print("Sending: ", send_dict)
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_thumbnail_paths", json=send_dict)
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)

'''
6. Send count config
'''
input("6. Press any key to SET COUNT CONFIG")
d = {
  'sid':sid,
  'interval_mins':0.1, 
  'classes': config.LABELS
  }
print("Sending: ", d)
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/set_count_config", json=d)
print("Received: ", r.text)

'''
7. Send streams config
'''
input("7. Press any key to SET COUNTERS CONFIG")
streams_list = json.load(open("../data/side.json", "r"))
d = {'sid':sid, 'streams':streams_list}
print("Sending: ", d)
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/set_counters_config", json=d)
print("Received: ", r.text)

'''
8. Start Algorithm
'''
input("8. Press any key to START ALGORITHM")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/start", data=sid)
print(r.text)

'''
Get Classes (Anytime)
'''
input("Press any key to GET CLASSES")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_classes", data=sid)
print(r.json())

'''
Get SHEETS URL (Anytime)
'''
input("9. Press any key to GET SHEETS URL")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_sheets_url", data=sid)
print(r.text)

'''
Get counts (Anytime)
'''
input("10. Press any key to START GETTING COUNTS")
while r.text != 'done':
  time.sleep(1)

  for text in ["all_time", "period"]:
    r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_data_dict", json={'sid':sid, 'count':text})
    try:
      print(text, r.json())
    except:
      print(text, r.text)