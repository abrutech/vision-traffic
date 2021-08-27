import flask
import json
from yolov5 import CNN
import yaml
from collections import namedtuple

app = flask.Flask(__name__)

@app.route('/infer',methods=['POST'])
def infer():
    '''
    Inferece endpoint:
        - request
            - 'Content-Type': 'application/octet-stream'
            - body : binary data of uint8 image
        - response
            - binary data
    '''
    global cnn
    binary_input = flask.request.get_data()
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

    app.run()