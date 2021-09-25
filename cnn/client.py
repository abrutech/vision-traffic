import requests
from glob import glob
import cv2
from collections import namedtuple
from time import time
import yaml
import base64

IP_PORT = '18sw4k3a8k.execute-api.us-east-1.amazonaws.com'

input_path = 'test_data/input/*'
output_dir = 'test_data/output/'

config_dict = yaml.safe_load(open('config.yaml','r'))
config = namedtuple('Config', config_dict.keys())(**config_dict)

for image_path in glob(input_path):

    image = cv2.imread(image_path)
    image = cv2.resize(image,(config.CNN_W_IN,config.CNN_H_IN))
    image_cnn = cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
    im_bytes = image_cnn.tobytes()
    img_str = base64.b64encode(im_bytes).decode()
    req = {'image': img_str}

    time_start = time()

    resp = requests.post(
        url=f'https://{IP_PORT}/inference', 
        json=req)

    time_prediction = time()-time_start
    print(f'time for request: {time_prediction*1000:.0f} ms\n')
