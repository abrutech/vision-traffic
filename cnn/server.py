import flask
import json
from yolov5 import CNN
import yaml
from collections import namedtuple
import base64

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
    json_input = json.loads(flask.request.data)
    img_enc = json_input['image']
    img_bin = base64.b64decode(img_enc)

    out_bin = cnn.predict_server(img_bin)

    out_str = base64.b64encode(out_bin).decode()
    return {'out': out_str}

if __name__ == '__main__':
    ''' 
    Warmup (Load config.yamls, download model, setup) 
    '''
    global cnn
    config_dict = yaml.safe_load(open('config_secrets.yaml','r'))
    config_dict.update(yaml.safe_load(open('config_public.yaml','r')))
    config = namedtuple('Config', config_dict.keys())(**config_dict)
    cnn = CNN(config=config)

    app.run()