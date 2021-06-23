import requests
import json
import time

PUBLIC_IP = "103.4.10.233"
# PUBLIC_IP = "120.0.0.1"
filename = 'side_tiny.mp4'

'''
Test echo
'''
input("Press any key to TEST ECHO")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/echo", data="Echo back!")
print(r.text)

'''
Get Classes
'''
input("Press any key to GET CLASSES")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_classes", data="")
print(r.json())

'''
Get thumbnails
'''
input("Press any key to GET THUMBNAILS")
send_dict = {'filenames':[filename], 'height':384, 'width':640, 'num_thumbnails':10,'frames_between':10}
print("Sending: ", send_dict)
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_thumbnails", json=send_dict)
try:
  print("Received: ", r.json())
except:
  print("Error received: ", r.text)


'''
Send stream config
'''
input("Press any key to SEND STREAMS CONFIG")
d = json.load(open("../data/side.json", "r"))
d[0]['path'] = filename

print("Sending: ", d)
print("stream_config_dict to be sent", d)
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/streams_config", json=d)
print("Received: ", r.text)


'''
Get counts
'''
input("")
while r.text != 'done':
  time.sleep(1)

  for text in ["all_time", "period"]:
    r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_data_dict", data=text)
    try:
      print(text, r.json())
    except:
      print(text, r.text)