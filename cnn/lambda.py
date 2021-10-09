import json
from yolov5 import CNN
import yaml
from collections import namedtuple
gpu = -1

def infer(event, context):
    '''
    Inferece endpoint:
        - request
            - 'Content-Type': 'application/octet-stream'
            - body : binary data of uint8 image
        - response
            - binary data
    '''
    global cnn
    binary_input = json.loads(event["body"])
    binary_output = cnn.predict_server(binary_input)
    return binary_output

if __name__ == '__main__':
    ''' 
    Warmup (Load config.yamls, download model, setup) 
    '''
    global cnn
    config_dict = yaml.safe_load(open('config_secrets.yaml','r'))
    config_dict.update(yaml.safe_load(open('config_public.yaml','r')))
    config = namedtuple('Config', config_dict.keys())(**config_dict)
    cnn = CNN(config=config)
