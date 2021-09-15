import requests
from glob import glob
import cv2
from collections import namedtuple
from bbox_utils import draw_boxes, BoundBox
import os
from time import time
import numpy as np
import torch
import yaml
import matplotlib.pyplot as plt

IP_PORT = '18sw4k3a8k.execute-api.us-east-1.amazonaws.com'

input_path = 'test_data/input/*'
output_dir = 'test_data/output/'

config_dict = yaml.safe_load(open('config.yaml','r'))
config = namedtuple('Config', config_dict.keys())(**config_dict)

for image_path in glob(input_path):

    image = cv2.imread(image_path)
    image = cv2.resize(image,(config.CNN_W_IN,config.CNN_H_IN))
    image_cnn = cv2.cvtColor(image,cv2.COLOR_BGR2RGB)

    time_start = time()
    
    '''Request'''
    binary_out = requests.post(
        url=f'https://{IP_PORT}/inference', 
        data=image_cnn.tobytes(), 
        headers={'Content-Type': 'application/octet-stream'}
        )

    time_prediction = time()-time_start
    print(f'time for request: {time_prediction*1000:.0f} ms\n')
    
    '''Decode'''
    pred = np.frombuffer(binary_out.content, dtype=np.float32).reshape((-1,len(config.LABELS)+5))
    bboxes = [BoundBox(torch.from_numpy(arr)) for arr in pred]

    ''' Show and save'''
    image = draw_boxes(image, bboxes, labels=config.LABELS)

    plt.imshow(image[:,:,::-1])
    plt.show()

    base_name = os.path.splitext(os.path.basename(image_path))[0]
    out_path = output_dir + base_name + "_det.png"
    cv2.imwrite(out_path, image)

    print('in_path: ', image_path)
    print('out_path: ', out_path)
