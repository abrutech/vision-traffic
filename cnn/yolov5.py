import cv2
import torch
from numpy import random
import time
from pathlib import Path
import matplotlib.pyplot as plt
import math
from glob import glob
from time import time
import os
from torch._C import device
from torchvision import transforms

if __package__ == 'cnn':
    from cnn.bbox_utils import BoundBox, draw_boxes, non_max_suppression
else:
    from bbox_utils import BoundBox, draw_boxes, non_max_suppression


class Config:
    def __init__(self):
        self.CNN_DEVICE = 'cpu'
        self.CNN_WEIGHTS_CPU_PATH ='./yolov5s_scripted_cpu.pt'
        self.CNN_WEIGHTS_CPU_EIA_PATH ='./yolov5s_scripted_cpu_eia.pt'
        self.CNN_WEIGHTS_CUDA_PATH ='./yolov5s_scripted_half.pt'
        self.CNN_WEIGHTS_CPU_GDRIVE_ID = ''
        self.CNN_WEIGHTS_CUDA_GDRIVE_ID = ''
        self.CNN_WEIGHTS_CPU_EIA_GDRIVE_ID = ''
        self.CNN_TEST_INPUT_DIR ='../test_data/input/'
        self.CNN_TEST_OUTPUT_DIR = '../test_data/output/'
        self.CNN_W_IN = 640
        self.CNN_H_IN = 384
        self.CNN_CONF_THRES = 0.25 
        self.CNN_IOU_THRES = 0.45
        self.CNN_AGNOSTIC_NMS = True
        self.CNN_STRIDE = 32
        self.LABELS = ['MCL:motorcycle', 'TWL:three-wheeler', 'CAR:car/jeep/cab', 'VAN:van', 'MBU:bus_medium/rosa_bus', 'LBU:bus_large', 'LGV:crew_cab/large_cab/lorry_small', 'MG1:lorry_medium/cantor', 'MG2:lorry_large', 'HG3:3_axle_combined', 'AG3:3_axle_articulated', 'AG4:4_axle', 'AG5:5_axle', 'AG6:6_axle', 'FVH:farm_vehicle/tractor/land_master', 'person', 'bicycle', 'train']

class CNN:
    def __init__(self, config):
        '''
        Initialize
        '''

        self.config = config
        self.device = config.CNN_DEVICE

        if self.device == 'cuda' and not torch.cuda.is_available():
            print("ERROR: cuda not available, but specified in config")
            exit()

        self.dtype = torch.float if self.device == 'cpu' else torch.half # half is supported only on cuda
        self.norm_tensor = torch.tensor([config.CNN_W_IN,config.CNN_H_IN,config.CNN_W_IN,config.CNN_H_IN,1], device=self.device, dtype=self.dtype)
        self.norm_tensor = torch.cat([self.norm_tensor, torch.ones([len(self.config.LABELS)], device=self.device, dtype=self.dtype)],0)

        '''
        Download weights from Google Drive
        '''
        try:
            import torcheia
            weights_path = self.config.CNN_WEIGHTS_CPU_EIA_PATH
            gdrive_id = self.config.CNN_WEIGHTS_CPU_EIA_GDRIVE_ID
        except ImportError:
            if self.device == 'cuda':
                weights_path = self.config.CNN_WEIGHTS_CUDA_PATH
                gdrive_id = self.config.CNN_WEIGHTS_CUDA_GDRIVE_ID
            else: 
                weights_path = self.config.CNN_WEIGHTS_CPU_PATH
                gdrive_id = self.config.CNN_WEIGHTS_CPU_GDRIVE_ID

        if not os.path.exists(weights_path):
            os.system('pip install gdown')
            import gdown
            url = f'https://drive.google.com/uc?id={gdrive_id}'
            gdown.download(url, weights_path, quiet=False)

        '''
        Load Model
        '''
        try:
            import torcheia
            print("---------USING EIA-------")
            self.model = torch.jit.load(weights_path, map_location=torch.device('cpu'))
            torch._C._jit_set_profiling_executor(False)
            self.model = torcheia.jit.attach_eia(self.model, 0)
        except ImportError:
            print("--------EIA NOT FOUND-------")
            if self.device == 'cuda':
                self.model = torch.jit.load(weights_path).to('cuda').half()
            else:
                self.model = torch.jit.load(weights_path).to('cpu')
        torch.set_grad_enabled(False)
        torch.jit.optimized_execution(True).__enter__()

        '''
        Transforms to preprocess image
        '''
        class Prep(torch.nn.Module):
            def __init__(self):
                super(Prep, self).__init__()

            def forward(self, x):
                x = x.permute(2,0,1)
                x = x[None,:,:,:]
                x = x/255.0
                return x

        tf = torch.nn.Sequential(Prep())
        self.scripted_transforms = torch.jit.script(tf)

    def predict_bboxes(self, frame):
        '''
        Custom predict function
            input : torch.Tensor - (1,3,H,W)
            output: list[BoundBox()] 
        '''

        cnn_frame = cv2.resize(frame,(self.config.CNN_W_IN,self.config.CNN_H_IN))
        cnn_frame = cv2.cvtColor(cnn_frame,cv2.COLOR_BGR2RGB)
        
        tensor = self.scripted_transforms(torch.tensor(cnn_frame,dtype=self.dtype,device=self.device))

        pred = self.model.forward(tensor)
        pred = non_max_suppression(pred[0], self.config.CNN_CONF_THRES, self.config.CNN_IOU_THRES, classes=None, agnostic=self.config.CNN_AGNOSTIC_NMS, multi_label=True, dtype=self.dtype)
        
        return [BoundBox(tensor/self.norm_tensor) for tensor in pred[0]]

    def show_on_image(self, image):
        plt.imshow(image[:, :, ::-1])
        plt.show()

if __name__ == '__main__':
    time_start = time()

    config = Config()
    cnn = CNN(config=config)

    time_setup = time() - time_start
    print(f"Time setup: {time_setup*1000:.0f} ms\n")

    input_path = 'test_data/input/*'
    output_dir = 'test_data/output/'

    for image_path in glob(input_path):

        image = cv2.imread(image_path)
        image = cv2.resize(image,(config.CNN_W_IN,config.CNN_H_IN))
        image = cv2.cvtColor(image,cv2.COLOR_BGR2RGB)
        tensor = CNN.prep_tensor(image)

        time_start = time()
        bboxes = cnn.predict_bboxes(tensor)
        time_prediction = time()-time_start

        image = draw_boxes(image, bboxes, labels=config.LABELS)
        cnn.show_on_image(image)

        base_name = os.path.splitext(os.path.basename(image_path))[0]
        out_path = output_dir + base_name + "_det.png"
        cv2.imwrite(out_path, image)

        print('in_path: ', image_path)
        print('out_path: ', out_path)
        print(f'time for prediction: {time_prediction*1000:.0f} ms\n')
