import cv2
import numpy as np
import copy
import time
import logging
from other.drawing import Drawing

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2019, Final Year Project"
__credits__ = ["Abarajithan G", "Chinthana Wimalasuriya"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Research"


class Vehicle_Counter:
    def __init__(self,
                 cnn,
                 tracker,
                 streams_manager,
                 config
                 ):
        self.cnn = cnn
        self.tracker = tracker
        self.num_cycles = 0
        self.streams_manager = streams_manager
        self.prev_seconds = 0

    def after_frame(self, frame, is_detect, save_count, config):
        '''
        Gamma correction
        '''
        if frame is None:
            return

        frame_gamma = copy.deepcopy(frame)
        frame_gamma = 255 * (frame_gamma/255)**(1/config.GAMMA)
        frame_gamma = frame_gamma.astype(np.uint8)
        frame_resized = cv2.resize(frame_gamma,
                                   (config.W_NN_INPUT, config.H_NN_INPUT))

        if is_detect:
            bboxes = self.cnn.predict(image=frame_resized)
        else:
            bboxes = []

        self.tracker.track(bboxes=bboxes,
                           frame=frame_resized,
                           is_detect=is_detect,
                           config=config)

        self.update_lane_measures(config=config)

        Drawing.visual_debug(frame=frame,
                             bboxes=bboxes,
                             tracks=self.tracker.tracks,
                             tracks_leaving=self.tracker.tracks_leaving,
                             points_in=self.streams_manager.streamer.POINTS_IN,
                             save_count=save_count,
                             video_writer=self.streams_manager.streamer.video_writer,
                             config=config)  # self.cnn.LABELS
        save_count += 1

    def update_lane_measures(self, config):
        for track in self.tracker.tracks_leaving:

            '''
            Hold ghost tracks to prevent double counting
            '''

            if track.left_count > config.GHOST_BOX_DURATIONS_FRAMES[track.label_i]:
                self.tracker.tracks_leaving.remove(track)
                continue

            elif track.left_count == 0:
                '''
                Counting
                '''
                lane = config.LANES[track.leaving_lane_i]
                lane.type_counts[track.label_i] += 1

                '''
                TIME HEADWAY

                * Time elapsed (seconds) between front bumper of previous vehicle
                    and front bumper of this vehicle crossing counting line
                * In the same lane
                '''
                frame_i = self.streams_manager.streamer.frame_i
                timestamp_s = frame_i / self.streams_manager.streamer.VIDEO_FPS

                track.time_headway_s = timestamp_s - lane.prev_vehicle_timestamp_s
                track.prev_vehicle_label_text = lane.prev_vehicle_label_text

                lane.prev_vehicle_timestamp_s = timestamp_s
                lane.prev_vehicle_label_text = track.label_text

                '''
                VELOCITY

                * After every tracking update, representative point of bbox is transformed
                    to warped space where pixels are propotional to meters
                * Warped_point (x,y) is subtrated from previous warped point to get delta_meters
                * Last N delta_meters are stored in a track
                * Median filter is applied to x, y coordinates seperately to find average
                * m/s is converted to kmph

                NOTE:
                * Experimented with applying median filter to r = sqrt(x**2 + y**2)
                * That gives slightly more error than applying median filter to (x,y) seperately

                '''

                if config.IS_MAPPING:
                    deltas_meters = np.array([delta for delta in track.deltas_meters
                                              if delta[0] is not None])
                    x_delta_meters = np.median(deltas_meters[0])
                    y_delta_meters = np.median(deltas_meters[1])

                    r_delta_meters = np.sqrt(
                        x_delta_meters**2 + y_delta_meters**2)

                    velocity_ms1 = r_delta_meters * config.TRACKING_FPS
                    velocity_kmph = velocity_ms1 * 3.6

                    track.velocity_kmph = int(velocity_kmph)

                '''
                SPACE HEADWAY
                '''

                '''
                DENSITY
                '''

                '''
                WRITE TO DATABASE
                '''
                timestamp_str = time.strftime('%H:%M:%S',
                                              time.gmtime(timestamp_s))

                if __debug__:
                    text = '\n'
                    text += track.label_text.upper() + '\n'
                    text += '------------------------------\n'
                    text += f'Lane             :  {lane.name}\n'
                    text += f'Speed            :  {track.velocity_kmph} km/h\n'
                    text += f'Time Headway     :  {track.time_headway_s:.1f} s\n'
                    text += f'Previous Vehicle :  {track.prev_vehicle_label_text.upper()}\n'
                    text += f'Frame            :  {frame_i}\n'
                    text += f'Timestamp        :  {timestamp_str}\n'

                    logging.info(text)

            track.left_count += 1

    def after_cycle(self, config):
        pass

    def after_video(self):
        self.prev_seconds = 0
        self.tracker.reset()
