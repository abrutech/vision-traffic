import torch
import sys
from collections import namedtuple
import yaml
sys.path.insert(0, './cnn/yolov5')

print("\n\n TO RUN FROM OLD TORCH \n\n")

config_dict = yaml.safe_load(open('config_secrets.yaml','r'))
config_dict.update(yaml.safe_load(open('config_public.yaml','r')))
config = namedtuple('Config', config_dict.keys())(**config_dict)

model = torch.load('cnn/latest_changed.pt').cpu()
shape = (config.NUM_BATCHES,3,config.WH_SHOW[1],config.WH_SHOW[0])

im = torch.randn(shape)
model = model.eval()
model.model[-1].export = not True
y = model(im)
model = torch.jit.trace(model,im)

torch.jit.save(model, 'cnn/latest_traced.pt')
