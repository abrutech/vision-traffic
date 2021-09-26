import torch
import matplotlib.pyplot as plt
import os
import numpy as np

if __package__ == 'cnn':
    from cnn.bbox_utils import BoundBox, draw_boxes
    from cnn.cnn_utils import non_max_suppression
else:
    from bbox_utils import BoundBox, draw_boxes
    from cnn_utils import non_max_suppression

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
        self.norm_tensor = self.norm_tensor.reshape((1,-1))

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
        
        tensor = self.scripted_transforms(torch.tensor(frame,dtype=self.dtype,device=self.device))

        pred = self.model.forward(tensor)
        pred = non_max_suppression(pred[0], self.config.CNN_CONF_THRES, self.config.CNN_IOU_THRES, classes=None, agnostic=self.config.CNN_AGNOSTIC_NMS, multi_label=True, dtype=self.dtype)
        norm = pred/self.norm_tensor
        print(norm.shape)

        return [BoundBox(tensor) for tensor in norm]

    def predict_server(self, frame_bytes):
        frame = np.frombuffer(frame_bytes, dtype=np.uint8).reshape(self.config.CNN_H_IN, self.config.CNN_W_IN,3)
        
        tensor = self.scripted_transforms(torch.tensor(frame, dtype=self.dtype, device=self.device))
        pred = self.model.forward(tensor)
        pred = non_max_suppression(pred[0], self.config.CNN_CONF_THRES, self.config.CNN_IOU_THRES, classes=None, agnostic=self.config.CNN_AGNOSTIC_NMS, multi_label=True, dtype=self.dtype)
        norm = pred/self.norm_tensor

        return norm.detach().numpy().tobytes()


    def show_on_image(self, image):
        plt.imshow(image[:, :, ::-1])
        plt.show()

if __name__ == '__main__':

    import yaml
    from collections import namedtuple
    import cv2
    from time import time
    from glob import glob

    config_dict = yaml.safe_load(open('config.yaml','r'))
    config = namedtuple('Config', config_dict.keys())(**config_dict)

    time_start = time()

    cnn = CNN(config=config)

    time_setup = time() - time_start
    print(f"Time setup: {time_setup*1000:.0f} ms\n")

    input_path = 'cnn/test_data/input/*'
    output_dir = 'cnn/test_data/output/'

    for image_path in glob(input_path):

        image = cv2.imread(image_path)
        image = cv2.resize(image,(config.CNN_W_IN,config.CNN_H_IN))
        image_cnn = cv2.cvtColor(image,cv2.COLOR_BGR2RGB)

        time_start = time()
        bboxes = cnn.predict_bboxes(image_cnn)
        time_prediction = time()-time_start

        image = draw_boxes(image, bboxes, labels=config.LABELS)
        cnn.show_on_image(image)

        base_name = os.path.splitext(os.path.basename(image_path))[0]
        out_path = output_dir + base_name + "_det.png"
        cv2.imwrite(out_path, image)

        print('in_path: ', image_path)
        print('out_path: ', out_path)
        print(f'time for prediction: {time_prediction*1000:.0f} ms\n')
