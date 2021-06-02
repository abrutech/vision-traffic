import requests
import json
import time

PUBLIC_IP = "103.4.10.233"
# PUBLIC_IP = "120.0.0.1"
filename = 'side_tiny.mp4'

'''
Test echo
'''
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/echo", data="Echo back!")
print(r.text)

'''
Get thumbnails
'''
input("")
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_thumbnails", data=filename)
print("Thumbnail paths: ", r.json())


'''
Send stream config
'''
input("")
d = json.load(open("../data/side.json", "r"))
d[0]['path'] = filename

print("stream_config_dict to be sent", d)
r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/streams_config", json=d)
print("Response: ", r.text)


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