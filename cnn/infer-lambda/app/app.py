import json
from yolov5 import CNN
import yaml
from collections import namedtuple
import base64
from time import time


def infer(event, context):

    # time_start = time()
    global cnn
    json_input = json.loads(event["body"])
    img_enc = json_input['image']
    img_bin = base64.b64decode(img_enc)

    out_bin = cnn.predict_server(img_bin)

    out_str = base64.b64encode(out_bin).decode()
    return {'out': out_str}

''' 
Warmup (Load config.yamls, download model, setup) 
'''
global cnn
config_dict = yaml.safe_load(open('config_secrets.yaml','r'))
config_dict.update(yaml.safe_load(open('config_public.yaml','r')))
config = namedtuple('Config', config_dict.keys())(**config_dict)
cnn = CNN(config=config)
