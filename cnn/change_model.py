import torch
import torch.nn as nn
import sys
from collections import namedtuple
import yaml
sys.path.insert(0, './cnn/yolov5')

from models.experimental import attempt_load
from utils.activations import Hardswish, SiLU
from models.common import Conv

print("\n\n TO RUN FROM NEW TORCH \n\n")

config_dict = yaml.safe_load(open('config_secrets.yaml','r'))
config_dict.update(yaml.safe_load(open('config_public.yaml','r')))
config = namedtuple('Config', config_dict.keys())(**config_dict)

model = attempt_load('cnn/latest.pt').cpu()
shape = (config.NUM_BATCHES,3,config.WH_SHOW[1], config.WH_SHOW[0])

# Input
img = torch.zeros(shape).cpu()  # image size(1,3,320,192) iDetection

# Update model
for k, m in model.named_modules():
    m._non_persistent_buffers_set = set()  # pytorch 1.6.0 compatibility
    if isinstance(m, Conv):  # assign export-friendly activations
        if isinstance(m.act, nn.Hardswish):
            m.act = Hardswish()
        elif isinstance(m.act, nn.SiLU):
            m.act = SiLU()
    # elif isinstance(m, models.yolo.Detect):
    #     m.forward = m.forward_export  # assign forward (optional)
model.model[-1].export = not True  # set Detect() layer grid export
y = model(img)  # dry run

torch.save(model, 'cnn/latest_changed.pt')