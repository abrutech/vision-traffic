import os
import logging
import cv2
import numpy as np
import copy

from cnn.yolov2 import CNN
from config import config, Lane
from video_streamers.video_streamers import Single_Video_Streamer, Multiple_Video_Streamer, Frame_Streamer
from tracker.iou_tracker import IOU_Tracker
from timer.delta_timer import Timer
from sensor.weighted_flow_sensor import Weighted_Flow_Sensor

# if config.MQTT_PUBLISH:
#     from communication.mqtt_thingspeak import MQTT_Client

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"

os.environ['TF_CPP_MIN_LOG_LEVEL'] = '3'
logging.getLogger('tensorflow').setLevel(logging.FATAL)


class Video_Counter:
    def __init__(self,
                 cnn,
                 tracker,
                 lanes,
                 config
                 ):
        self.cnn = cnn
        self.tracker = tracker
        self.num_cycles = 0

        self.lanes = lanes

    def after_frame(self, frame, num_frames, config):
        '''
        Gamma correction
        '''
        frame_gamma = copy.deepcopy(frame)
        frame_gamma = 255 * (frame_gamma/255)**(1/config.GAMMA)
        frame_gamma = frame_gamma.astype(np.uint8)

        bboxes = self.frame_to_bboxes(frame=frame_gamma, config=config)

        # '''
        # Enlarge motorbikes
        # '''
        # for bbox in bboxes:
        #     if np.argmax(bbox.classes) == 0:
        #         x = (bbox.xmax + bbox.xmin)/2
        #         w = (bbox.xmax - bbox.xmin)
        #         w *= 2
        #         bbox.xmax = x + w/2
        #         bbox.xmin = x - w/2

        self.tracker.associate(bboxes=bboxes,
                               config=config)
        if config.SHOW_TRACKING:
            frame = self.tracker.draw_tracking(frame, bboxes=bboxes,
                                               LABELS=self.cnn.LABELS,
                                               lanes = self.lanes,
                                               config=config)  # self.cnn.LABELS
        self.update_lane_measures(config=config)

        return frame

    def frame_to_bboxes(self, frame, config):

        if frame is None:
            return 'Empty frame'

        frame = cv2.resize(frame, (config.W_NN_INPUT, config.H_NN_INPUT))
        return self.cnn.predict(image=frame)

    def update_lane_measures(self, config):
        for track in self.tracker.tracks_leaving:

            '''
            Hold ghost tracks to prevent double counting
            '''
            if track.left_count > config.GHOST_BOX_DURATIONS[track.label_i]:
                self.tracker.tracks_leaving.remove(track)
                return
            
            elif track.left_count == 0:
                x_center = (track.bbox_last.xmax + track.bbox_last.xmin)/2

                for lane in self.lanes:

                    if lane.is_leaving_via(xmax=track.bbox_last.xmax, x_center=x_center, config=config):
                        lane.counts[track.label_i] += 1
            
            track.left_count += 1

def count_from_video(config, file_path, lanes):

    streamer = Single_Video_Streamer(file_path=file_path,config=config)
    
    sensor = Video_Counter(cnn=CNN(WEIGHTS_PATH=config.WEIGHTS_PATH,
                                    LABELS=config.LABELS,
                                    IMAGE_H=config.H_NN_INPUT,
                                    IMAGE_W=config.W_NN_INPUT,
                                    OBJ_THRESHOLD=config.OBJ_THRESHOLD,
                                    NMS_THRESHOLD=config.NMS_THRESHOLD,
                                    ANCHORS=config.ANCHORS),
                            tracker=IOU_Tracker(),
                            lanes = lanes,
                            config=config)

    # if config.MQTT_PUBLISH:
    #     mqtt_client= MQTT_Client()

    if config.SAVE_TRACKING_FRAMES:
        save_count = 0

    if config.SAVE_TRACKING_VIDEO:
        in_filename = file_path.split('/')[-1]

        streamer.video_writer = cv2.VideoWriter(config.LOG_PATH + 'out_' + in_filename + '.avi',
                                            cv2.VideoWriter_fourcc(
                                                *'XVID'),
                                            # FPS
                                            float(config.PROCESSING_FPS),
                                            # Size
                                            (config.W_SHOW, config.H_SHOW)
                                            )
    while True:
        frame = streamer.get_frame(config=config)

        if frame is not None:  # Valid frame
            frame = sensor.after_frame(frame=frame,
                                       num_frames=streamer.num_frames,
                                       config=config)

            if config.SAVE_TRACKING_FRAMES:
                cv2.imwrite(config.LOG_PATH + 'debug_frames/' + streamer.filename +
                            str(save_count)+'.jpg', frame)
                save_count += 1
            if config.SAVE_TRACKING_VIDEO:
                streamer.video_writer.write(frame)
            if config.SHOW_TRACKING:
                cv2.imshow('Tracking', frame)
                cv2.waitKey(25)

        else:   # Video done

            # if config.MQTT_PUBLISH:
            #     data += [sum(data)]
            #     print("DATA--------------------------->", data)
            #     mqtt_client.publish(data)

            for lane in sensor.lanes:
                for i in range(len(config.LABELS)):
                    print(lane.name, config.LABELS[i], lane.counts[i])

            print("Video Done")
            cv2.destroyAllWindows()
            break

if __name__ == '__main__':

    file_path   = './data/video_input/n.MOV'
    lanes       = [
        Lane(name='r',
             adjustment=1,
             x_limits=(11/384, 121/384),
             counts = [0] * len(config.LABELS)),
        Lane(name='c',
             adjustment=1,
             x_limits=(121/384, 209/384),
             counts = [0] * len(config.LABELS)),
        Lane(name='l',
             adjustment=1,
             x_limits=(209/384, 383/384),
             counts = [0] * len(config.LABELS)),
    ]

    count_from_video(config=config, file_path=file_path, lanes=lanes)