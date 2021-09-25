import json
from yolov5 import CNN
import yaml
from collections import namedtuple
import base64
from time import time


def infer(event, context):

    time_start = time()
    # global cnn
    # print(f'CNN load time: {(time()-time_start)*1000:.0f} ms\n')
    # json_input = json.loads(event["body"])
    # img_enc = json_input['image']
    # img_bin = base64.b64decode(img_enc)
    # print(f'decode time: {(time()-time_start)*1000:.0f} ms\n')

    # out_bin = cnn.predict_server(img_bin)
    # print(f'predict time: {(time()-time_start)*1000:.0f} ms\n')

    # out_str = base64.b64encode(out_bin).decode()
    print(f'time for request: {(time()-time_start)*1000:.0f} ms\n')
    return {'out': ''}

''' 
Warmup (Load config.yaml, download model, setup) 
'''
global cnn
config_dict = yaml.safe_load(open('config.yaml','r'))
config = namedtuple('Config', config_dict.keys())(**config_dict)
cnn = CNN(config=config)
