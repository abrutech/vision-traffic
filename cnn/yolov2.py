'''
YOLOv2 CNN trained on Sri Lankan traffic image dataset (september version)
Any CNN to be used with this module can be packed as a class in this template
'''

from keras.models import Sequential, Model
from keras.layers import Reshape, Activation, Conv2D, Input, MaxPooling2D, BatchNormalization, Flatten, Dense, Lambda
from keras.layers.advanced_activations import LeakyReLU
from keras.callbacks import EarlyStopping, ModelCheckpoint, TensorBoard
from keras.optimizers import SGD, Adam, RMSprop
from keras.layers.merge import concatenate
import matplotlib.pyplot as plt
import keras.backend as K
import tensorflow as tf
import imgaug as ia
from tqdm import tqdm
from imgaug import augmenters as iaa
import numpy as np
import pickle
import os
import cv2
import logging

'''
When loading from outside the module, __package__ is none and cnn.* is used.
When loading from inside the module, import directly
'''
if __package__ == 'cnn':
    from cnn.preprocessing import parse_annotation, BatchGenerator
    from cnn.utils import WeightReader, decode_netout, draw_boxes
else:
    from preprocessing import parse_annotation, BatchGenerator
    from utils import WeightReader, decode_netout, draw_boxes

__author__ = "Tehara Fonseka"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Tehara Fonseka", "Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


tf.compat.v1.logging.set_verbosity(tf.compat.v1.logging.ERROR)


class CNN:
    def __init__(self, config):

        self.WEIGHTS_PATH = config.WEIGHTS_PATH
        self.IMAGE_H = config.H_NN_INPUT
        self.IMAGE_W = config.W_NN_INPUT
        self.ANCHORS = config.ANCHORS
        self.LABELS = config.LABELS
        self.OBJ_THRESHOLD = config.OBJ_THRESHOLD  # 0.5
        self.NMS_THRESHOLD = config.NMS_THRESHOLD  # 0.45
        self.GAMMA = config.GAMMA

        self.GRID_H = self.IMAGE_H // 32
        self.GRID_W = self.IMAGE_W // 32

        self.NUM_ANCHORS = len(self.ANCHORS) // 2
        self.NUM_CLASSES = len(self.LABELS)

        self.CLASS_WEIGHTS = np.ones(self.NUM_CLASSES, dtype='float32')
        self.TRUE_BOX_BUFFER = 50

        self.Yolo_3C_model = None

        # Suppress Tensorflow warnings
        os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
        logging.getLogger('tensorflow').setLevel(logging.FATAL)

        self.build()

    def space_to_depth_x2(self, x):
        return tf.space_to_depth(x, block_size=2)

    def build(self):
        image = Input(shape=(self.IMAGE_H, self.IMAGE_W, 3))
        true_boxes = Input(shape=(1, 1, 1, self.TRUE_BOX_BUFFER, 4))

        # Layer 1
        x = Conv2D(32, (3, 3), strides=(1, 1), padding='same',
                   name='conv_1', use_bias=False)(image)
        x = BatchNormalization(name='norm_1')(x)
        x = LeakyReLU(alpha=0.1)(x)
        x = MaxPooling2D(pool_size=(2, 2))(x)

        # Layer 2
        x = Conv2D(64, (3, 3), strides=(1, 1), padding='same',
                   name='conv_2', use_bias=False)(x)
        x = BatchNormalization(name='norm_2')(x)
        x = LeakyReLU(alpha=0.1)(x)
        x = MaxPooling2D(pool_size=(2, 2))(x)

        # Layer 3
        x = Conv2D(128, (3, 3), strides=(1, 1), padding='same',
                   name='conv_3', use_bias=False)(x)
        x = BatchNormalization(name='norm_3')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 4
        x = Conv2D(64, (1, 1), strides=(1, 1), padding='same',
                   name='conv_4', use_bias=False)(x)
        x = BatchNormalization(name='norm_4')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 5
        x = Conv2D(128, (3, 3), strides=(1, 1), padding='same',
                   name='conv_5', use_bias=False)(x)
        x = BatchNormalization(name='norm_5')(x)
        x = LeakyReLU(alpha=0.1)(x)
        x = MaxPooling2D(pool_size=(2, 2))(x)

        # Layer 6
        x = Conv2D(256, (3, 3), strides=(1, 1), padding='same',
                   name='conv_6', use_bias=False)(x)
        x = BatchNormalization(name='norm_6')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 7
        x = Conv2D(128, (1, 1), strides=(1, 1), padding='same',
                   name='conv_7', use_bias=False)(x)
        x = BatchNormalization(name='norm_7')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 8
        x = Conv2D(256, (3, 3), strides=(1, 1), padding='same',
                   name='conv_8', use_bias=False)(x)
        x = BatchNormalization(name='norm_8')(x)
        x = LeakyReLU(alpha=0.1)(x)
        x = MaxPooling2D(pool_size=(2, 2))(x)

        # Layer 9
        x = Conv2D(512, (3, 3), strides=(1, 1), padding='same',
                   name='conv_9', use_bias=False)(x)
        x = BatchNormalization(name='norm_9')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 10
        x = Conv2D(256, (1, 1), strides=(1, 1), padding='same',
                   name='conv_10', use_bias=False)(x)
        x = BatchNormalization(name='norm_10')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 11
        x = Conv2D(512, (3, 3), strides=(1, 1), padding='same',
                   name='conv_11', use_bias=False)(x)
        x = BatchNormalization(name='norm_11')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 12
        x = Conv2D(256, (1, 1), strides=(1, 1), padding='same',
                   name='conv_12', use_bias=False)(x)
        x = BatchNormalization(name='norm_12')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 13
        x = Conv2D(512, (3, 3), strides=(1, 1), padding='same',
                   name='conv_13', use_bias=False)(x)
        x = BatchNormalization(name='norm_13')(x)
        x = LeakyReLU(alpha=0.1)(x)

        skip_connection = x

        x = MaxPooling2D(pool_size=(2, 2))(x)

        # Layer 14
        x = Conv2D(1024, (3, 3), strides=(1, 1), padding='same',
                   name='conv_14', use_bias=False)(x)
        x = BatchNormalization(name='norm_14')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 15
        x = Conv2D(512, (1, 1), strides=(1, 1), padding='same',
                   name='conv_15', use_bias=False)(x)
        x = BatchNormalization(name='norm_15')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 16
        x = Conv2D(1024, (3, 3), strides=(1, 1), padding='same',
                   name='conv_16', use_bias=False)(x)
        x = BatchNormalization(name='norm_16')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 17
        x = Conv2D(512, (1, 1), strides=(1, 1), padding='same',
                   name='conv_17', use_bias=False)(x)
        x = BatchNormalization(name='norm_17')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 18
        x = Conv2D(1024, (3, 3), strides=(1, 1), padding='same',
                   name='conv_18', use_bias=False)(x)
        x = BatchNormalization(name='norm_18')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 19
        x = Conv2D(1024, (3, 3), strides=(1, 1), padding='same',
                   name='conv_19', use_bias=False)(x)
        x = BatchNormalization(name='norm_19')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 20
        x = Conv2D(1024, (3, 3), strides=(1, 1), padding='same',
                   name='conv_20', use_bias=False)(x)
        x = BatchNormalization(name='norm_20')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 21
        skip_connection = Conv2D(64, (1, 1), strides=(
            1, 1), padding='same', name='conv_21', use_bias=False)(skip_connection)
        skip_connection = BatchNormalization(name='norm_21')(skip_connection)
        skip_connection = LeakyReLU(alpha=0.1)(skip_connection)
        skip_connection = Lambda(self.space_to_depth_x2)(skip_connection)

        x = concatenate([skip_connection, x])

        # Layer 22
        x = Conv2D(1024, (3, 3), strides=(1, 1), padding='same',
                   name='conv_22', use_bias=False)(x)
        x = BatchNormalization(name='norm_22')(x)
        x = LeakyReLU(alpha=0.1)(x)

        # Layer 23
        x = Conv2D(self.NUM_ANCHORS * (4 + 1 + self.NUM_CLASSES), (1, 1),
                   strides=(1, 1), padding='same', name='conv_23')(x)
        output = Reshape(
            (self.GRID_H, self.GRID_W, self.NUM_ANCHORS, 4 + 1 + self.NUM_CLASSES))(x)

        # small hack to allow true_boxes to be registered when Keras build the model
        # for more information: https://github.com/fchollet/keras/issues/2790
        output = Lambda(lambda args: args[0])([output, true_boxes])

        self.Yolo_3C_model = Model([image, true_boxes], output)
        self.Yolo_3C_model.load_weights(self.WEIGHTS_PATH)

    def predict(self, image):  # image is a numpy array of shape HWC
        '''
        Gamma Correction
        '''
        image = cv2.resize(image, (self.IMAGE_W, self.IMAGE_H))
        image = (image/255)**(1/self.GAMMA)
        image = image[:, :, ::-1]
        image = np.expand_dims(image, 0)

        dummy_array = np.zeros((1, 1, 1, 1, self.TRUE_BOX_BUFFER, 4))

        netout = self.Yolo_3C_model.predict([image, dummy_array])

        boxes = decode_netout(netout[0],
                              obj_threshold=self.OBJ_THRESHOLD,
                              nms_threshold=self.NMS_THRESHOLD,
                              anchors=self.ANCHORS,
                              nb_class=self.NUM_CLASSES)
        return boxes

    def show_on_image(self, image, bboxes):
        image = draw_boxes(image, bboxes, labels=self.LABELS)
        plt.imshow(image[:, :, ::-1])
        plt.show()


if __name__ == '__main__':

    from glob import glob
    from time import time

    class Config:
        def __init__(self):
            self.WEIGHTS_PATH = 'yolov2_weights_oct.h5'
            self.H_NN_INPUT = 384
            self.W_NN_INPUT = 384
            self.ANCHORS = [0.57273, 0.677385, 1.87446, 2.06253,
                            3.33843, 5.47434, 7.88282, 3.52778, 9.77052, 9.16828]
            self.LABELS = ['motorbike', 'three-wheeler', 'car', 'truck']
            self.OBJ_THRESHOLD = 0.25
            self.NMS_THRESHOLD = 0.3
            self.GAMMA = 2.2

    time_start = time()
    cnn = CNN(config=Config())
    time_setup = time() - time_start
    print(f"Time setup: {time_setup*1000:.0f} ms\n")

    input_path = 'test_data\\input\\*'
    output_dir = 'test_data\\output\\'

    for image_path in glob(input_path):

        image = cv2.imread(image_path)

        time_start = time()
        bboxes = cnn.predict(image)
        time_prediction = time()-time_start

        cnn.show_on_image(image, bboxes)

        base_name = os.path.splitext(os.path.basename(image_path))[0]
        out_path = output_dir + base_name + "_det.png"
        cv2.imwrite(out_path, image)

        print('in_path: ', image_path)
        print('out_path: ', out_path)
        print(f'time for prediction: {time_prediction*1000:.0f} ms\n')
