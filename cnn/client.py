import requests
from glob import glob
import cv2
from collections import namedtuple
from bbox_utils import draw_boxes, BoundBox
import os
from time import time
import numpy as np
import yaml
import matplotlib.pyplot as plt
import base64
from collections import namedtuple
config_dict = yaml.safe_load(open('config.yaml','r'))
config = namedtuple('Config', config_dict.keys())(**config_dict)

# IP_LAMBDA = '18sw4k3a8k.execute-api.us-east-1.amazonaws.com'
# ENDPOINT = f'https://{IP_LAMBDA}/inference'
ENDPOINT = config.LAMBDA_ENDPOINT

input_path = 'cnn/test_data/input/*'
output_dir = 'cnn/test_data/output/'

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

    resp = requests.post(url=ENDPOINT, json=req)

    time_prediction = time()-time_start
    print(f'time for request: {time_prediction*1000:.0f} ms\n')
    
    '''Decode'''
    print(resp.json().keys())
    out_enc = resp.json()['out']
    out_bin = base64.b64decode(out_enc)
    pred = np.frombuffer(out_bin, dtype=np.float32).reshape((-1,len(config.LABELS)+5))
    bboxes = [BoundBox(arr) for arr in pred]

    ''' Show and save'''
    image = draw_boxes(image, bboxes, labels=config.LABELS)

    plt.imshow(image[:,:,::-1])
    plt.show()

    base_name = os.path.splitext(os.path.basename(image_path))[0]
    out_path = output_dir + base_name + "_det.png"
    cv2.imwrite(out_path, image)

    print('in_path: ', image_path)
    print('out_path: ', out_path)
