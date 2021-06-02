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

  r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_info_all_time", data="")
  try:
    print("All Time: ", r.json())
  except:
    print("All Time: ", r.text)

  r = requests.post(f"http://{PUBLIC_IP}:5000/api/v1/get_info_period", data="")
  try:
    print("Period: ", r.json())
  except:
    print("Period: ", r.text)