import torch
import torchvision
import base64
import json
import numpy as np

from PIL import Image
from io import BytesIO

from yolov5 import CNN
import yaml
from collections import namedtuple


def infer(event, context):
    
    global cnn
    binary_input = json.loads(event["body"])
    binary_output = cnn.predict_server(binary_input)
    return binary_output

if __name__ == '__main__':
    ''' 
    Warmup (Load config.yaml, download model, setup) 
    '''
    global cnn
    config_dict = yaml.safe_load(open('config.yaml','r'))
    config = namedtuple('Config', config_dict.keys())(**config_dict)
    cnn = CNN(config=config)
