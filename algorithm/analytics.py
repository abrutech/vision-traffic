import logging
import cv2
import copy
import pprint

from cnn.yolov5 import CNN
from other.drawing import Drawing
from profiling.profiling import profile
from .interface import Data_Dict

@profile
def run_analytics(streamers, config, info_all_time, info_period):

    cnn = CNN(config)

    Data_Dict.set_template(streamers,config)
    info_all_time.__init__()

    '''
    For every stream
    '''
    for streamer in streamers:
        logging.info(f"Starting new stream: {streamer.STREAM_NAME}")

        '''
        For every frame
        '''
        while True:
            frame = streamer.get_frame()

            if frame is None:  # Done
                if config.SAVE_TRACKING_VIDEO:
                    streamer.video_writer.release()
                break

            debug_frame = copy.deepcopy(frame) if __debug__ else None

            bboxes = cnn.predict_bboxes(frame)

            streamer.sensor.tracker.track(bboxes=bboxes,
                                          frame=frame)

            info_frame = Data_Dict()
            streamer.sensor.measure(acc_dict=info_frame.d[streamer.label])

            '''
            Accumulate counts
            '''
            if not streamer.frame_i % streamer.COUNT_RESET_FRAMES:
                info_period.d[streamer.label] = copy.deepcopy(Data_Dict.template[streamer.label])

            for c in info_all_time.d[streamer.label]:
                for key in info_all_time.d[streamer.label][c]:
                    if key == 'counts':
                        for v in info_all_time.d[streamer.label][c][key]:
                            info_all_time.d[streamer.label][c][key][v] += info_frame.d[streamer.label][c][key][v]
                            info_period.d[streamer.label][c][key][v] += info_frame.d[streamer.label][c][key][v]
                    else:
                        info_all_time.d[streamer.label][c][key] += info_frame.d[streamer.label][c][key]
                        info_period.d[streamer.label][c][key] += info_frame.d[streamer.label][c][key]                

            if __debug__:
                for vehicle in streamer.sensor.counted_infos:
                    logging.info(vehicle)                

                pprint.pprint(info_all_time.zeroless)

                Drawing.visual_debug(frame=debug_frame,
                                    bboxes=bboxes,
                                    streamer=streamer,
                                    config=config)
                streamer.save_count += 1
                
                streamer.sensor.counted_infos = []

    if config.SHOW_TRACKING:
        cv2.destroyAllWindows()