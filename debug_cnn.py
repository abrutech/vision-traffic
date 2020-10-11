#!/usr/bin/env python
'''
Shows bounding boxes on a test image
'''

from cnn.yolov2 import CNN
import cv2
from glob import glob

if __name__ == '__main__':
    cnn = CNN(
        WEIGHTS_PATH='cnn/yolov2_weights_oct.h5',
        LABELS=['motorbike', 'three-wheeler', 'car', 'truck'],
        IMAGE_H=384,
        IMAGE_W=384,
        OBJ_THRESHOLD=0.25,
        NMS_THRESHOLD=0.3,
        ANCHORS=[0.57273, 0.677385, 1.87446, 2.06253,
                 3.33843, 5.47434, 7.88282, 3.52778, 9.77052, 9.16828]
    )
    path = '../notebooks/any_angle/*.png'
    out_dir = '../notebooks/any_angle/'
    image_paths = glob(path)

    for i, image_path in enumerate(image_paths):

        print('in_path: ', image_path)
        image = cv2.imread(image_path)

        cnn.show_on_image(image)

        out_path = out_dir + str(i) + "_det.png"
        cv2.imwrite(out_path, image)
        print('out_path: ', out_path)

    '''
    * cnn.show_on_image(image) calls cnn.predict(image)
    * cnn.predict(image) does the following
        - reshape image to (384,384)
        - normalize pixels to [0,1] by dividing by 255.0
        - runs the frame through the CNN (tensorflow 1.x, keras)
        - decodes the output tensor into a list of bboxes
        - returns bboxes
    '''
