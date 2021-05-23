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

if __package__ == 'cnn':
    from cnn.bbox_utils import BoundBox, draw_boxes
    from cnn.general import non_max_suppression
else:
    from bbox_utils import BoundBox, draw_boxes
    from general import non_max_suppression


class Config:
    def __init__(self):

        self.CNN_WEIGHTS_PATH ='yolov5s_scripted_half.pt'
        self.CNN_TEST_INPUT_DIR ='../test_data/input/'
        self.CNN_TEST_OUTPUT_DIR = '../test_data/output/'
        self.CNN_W_IN = 640
        self.CNN_H_IN = 384
        self.CNN_CONF_THRES = 0.25 
        self.CNN_IOU_THRES = 0.45
        self.CNN_AGNOSTIC_NMS = False
        self.CNN_STRIDE = 32
        self.LABELS = ['MCL:motorcycle', 'TWL:three-wheeler', 'CAR:car/jeep/cab', 'VAN:van', 'MBU:bus_medium/rosa_bus', 'LBU:bus_large', 'LGV:crew_cab/large_cab/lorry_small', 'MG1:lorry_medium/cantor', 'MG2:lorry_large', 'HG3:3_axle_combined', 'AG3:3_axle_articulated', 'AG4:4_axle', 'AG5:5_axle', 'AG6:6_axle', 'FVH:farm_vehicle/tractor/land_master', 'person', 'bicycle', 'train']

class CNN:
    def __init__(self, config):
        '''
        Initialize
        '''

        self.config = config
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.half = self.device != 'cpu'  # half precision only supported on CUDA
        self.dtype = torch.half if self.half else torch.float
        self.norm_tensor = torch.tensor([config.CNN_W_IN,config.CNN_H_IN,config.CNN_W_IN,config.CNN_H_IN,1,1], device=self.device, dtype=torch.half if self.half else self.float)

        if not os.path.exists(self.config.CNN_WEIGHTS_PATH):
            os.system('pip install gdown')
            import gdown
            url = f'https://drive.google.com/uc?id={self.config.CNN_WEIGHTS_GDRIVE_ID}'
            output = self.config.CNN_WEIGHTS_PATH
            gdown.download(url, output, quiet=False)

        self.model = torch.jit.load(self.config.CNN_WEIGHTS_PATH).cuda().half()

    def predict_bboxes(self, img):
        '''
        Custom predict function
            input : BGR (H,W,C)
            output: list[BoundBox()] 
        '''
        img = cv2.resize(img, (self.config.CNN_W_IN,self.config.CNN_H_IN))
        img = torch.from_numpy(img).to(self.device)
        img = img.permute(2,0,1).flip(0) # channel first, BGR->RGB
        img = img.half() if self.half else img.float()  # uint8 to fp16/32
        img /= 255.0  # 0 - 255 to 0.0 - 1.0
        img = img.unsqueeze(0)
        
        pred = self.model.forward(img)[0]
        pred = non_max_suppression(pred, self.config.CNN_CONF_THRES, self.config.CNN_IOU_THRES, classes=None, agnostic=self.config.CNN_AGNOSTIC_NMS, multi_label=True)
        
        return [BoundBox(tensor/self.norm_tensor) for tensor in pred[0]]

    def show_on_image(self, image, bboxes):
        image = draw_boxes(image, bboxes, labels=self.config.LABELS)
        # plt.imshow(image[:, :, ::-1])
        # plt.show()

    def predict_tensors(self,img):
        '''
        Predict part of the stripped down detect function from original library
            input : RGB (C,H,W)
            output: tensor 
        '''
        img = torch.from_numpy(img).to(self.device)
        img = img.half() if self.half else img.float()  # uint8 to fp16/32
        img /= 255.0  # 0 - 255 to 0.0 - 1.0
        img = img.unsqueeze(0)

        pred = self.model.forward(img)[0]
        pred = non_max_suppression(pred, self.config.CNN_CONF_THRES, self.config.CNN_IOU_THRES, classes=None, agnostic=self.config.CNN_AGNOSTIC_NMS)
        return pred[0]

    def detect_tensors(self):
        '''
        Bare bones version of the detect function. Loads data with torch dataloader, predicts, processes the tensors directly and stores the resulting images.
        '''
        # Set Dataloader
        dataset = LoadImages(self.config.CNN_TEST_INPUT_DIR, img_size=self.config.CNN_W_IN, stride=self.config.CNN_STRIDE)

        # Get self.config.LABELS and colors
        print('LABELS: \n', self.config.LABELS)
        colors = [[random.randint(0, 255) for _ in range(3)] for _ in self.config.LABELS]

        for path, img, im0s, vid_cap in dataset:

            det = self.predict_tensors(img)
            
            img = img[None,:]
            p, s, im0 = path, '', im0s
            p = Path(p)  # to Path
            save_path = str(Path(self.config.CNN_TEST_OUTPUT_DIR) / p.name)  # img.jpg
            s += '%gx%g ' % img.shape[2:]  # print string

            if len(det):
                # Rescale boxes from CNN_W_IN to im0 size
                det[:, :4] = scale_coords(img.shape[2:], det[:, :4], im0.shape).round()

                # Print results
                for c in det[:, -1].unique():
                    n = (det[:, -1] == c).sum()  # detections per class
                    s += f"{n} {self.config.LABELS[int(c)]}{'s' * (n > 1)}, "  # add to string

                # Write results
                for *xyxy, conf, cls in reversed(det):
                    label = f'{self.config.LABELS[int(cls)]} {conf:.2f}'
                    plot_one_box(xyxy, im0, label=label, color=colors[int(cls)], line_thickness=3)

            cv2.imwrite(save_path, im0)

if __name__ == '__main__':
    time_start = time()

    config = Config()
    cnn = CNN(config=config)

    time_setup = time() - time_start
    print(f"Time setup: {time_setup*1000:.0f} ms\n")

    abrutech_api = True

    if abrutech_api:
        input_path = 'test_data/input/*'
        output_dir = 'test_data/output/'

        for image_path in glob(input_path):

            image = cv2.imread(image_path)

            time_start = time()
            bboxes = cnn.predict_bboxes(image.copy())
            time_prediction = time()-time_start

            cnn.show_on_image(image, bboxes)

            base_name = os.path.splitext(os.path.basename(image_path))[0]
            out_path = output_dir + base_name + "_det.png"
            cv2.imwrite(out_path, image)

            print('in_path: ', image_path)
            print('out_path: ', out_path)
            print(f'time for prediction: {time_prediction*1000:.0f} ms\n')
    
    else:
        cnn.detect_tensors()