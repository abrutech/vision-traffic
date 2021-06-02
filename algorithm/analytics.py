import logging
import cv2
import copy
import pprint

from cnn.yolov5 import CNN
from other.drawing import Drawing
from profiling.profiling import profile
from .interface import remove_zeros_dict

@profile
def run_analytics(streamers, info_all_time, info_period, config):

    cnn = CNN(config)

    info_template = {
        streamer.label: {
            counter.label: {
                'counts': {vehicle_label: 0 for vehicle_label in config.LABELS},
                'sum_speed_kmph': 0,
                'sum_time_headway_s': 0,
                'sum_space_headway_m': 0
            } for counter in streamer.sensor.COUNTERS
    } for streamer in streamers}

    info_all_time = copy.deepcopy(info_template)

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

            info_frame = copy.deepcopy(info_template)
            streamer.sensor.measure(acc_dict=info_frame[streamer.label])

            '''
            Accumulate counts
            '''
            if not streamer.frame_i % streamer.COUNT_RESET_FRAMES:
                info_period[streamer.label] = copy.deepcopy(info_template[streamer.label])

            for c in info_all_time[streamer.label]:
                for key in info_all_time[streamer.label][c]:
                    if key == 'counts':
                        for v in info_all_time[streamer.label][c][key]:
                            info_all_time[streamer.label][c][key][v] += info_frame[streamer.label][c][key][v]
                            info_period[streamer.label][c][key][v] += info_frame[streamer.label][c][key][v]
                    else:
                        info_all_time[streamer.label][c][key] += info_frame[streamer.label][c][key]
                        info_period[streamer.label][c][key] += info_frame[streamer.label][c][key]                

            if __debug__:
                for vehicle in streamer.sensor.counted_infos:
                    logging.info(vehicle)                

                pprint.pprint(remove_zeros_dict(info_all_time))

                Drawing.visual_debug(frame=debug_frame,
                                    bboxes=bboxes,
                                    streamer=streamer,
                                    config=config)
                streamer.save_count += 1
                
                streamer.sensor.counted_infos = []

    if config.SHOW_TRACKING:
        cv2.destroyAllWindows()