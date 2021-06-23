import logging
import cv2
import copy
import pprint

from cnn.yolov5 import CNN
from .drawing import Drawing
from .profiling import profile
from .interface import Data_Dict

@profile
def run_analytics(streamers, config, data):

    cnn = CNN(config)
    info_frame = Data_Dict(streamers, config)

    '''
    For every stream
    '''
    for streamer in streamers:
        logging.info(f"Starting new stream: {streamer.STREAM_NAME}")

        '''
        For every frame
        '''
        while True:
            tensor, frame = streamer.get_frame()

            if frame is None:
                break

            bboxes = cnn.predict_bboxes(tensor)

            streamer.sensor.tracker.track(bboxes=bboxes)
            info_frame.reset()

            streamer.sensor.measure(acc_dict=info_frame.d[streamer.label])

            '''
            Accumulate counts
            '''
            if not streamer.frame_i % streamer.COUNT_RESET_FRAMES:
                data['info_period'].d[streamer.label] = copy.deepcopy(data['info_period'].sum_template[streamer.label])

            data['info_all_time'] += info_frame
            data['info_period'] += info_frame  

            data['visual']['frame'] = frame
            data['visual']['bboxes'] = bboxes
            data['visual']['streamer'] = streamer

            if __debug__:
                for vehicle in streamer.sensor.counted_infos:
                    logging.info(vehicle)                

                pprint.pprint(data['info_all_time'].zeroless)

                Drawing.visual_debug(**data['visual'],
                                    config=config)
                streamer.save_count += 1
                
                streamer.sensor.counted_infos = []

    if config.SHOW_TRACKING:
        cv2.destroyAllWindows()