'''
Helper class for visual debugging (drawing boxes, tracks, lanes on the frame)
'''

import numpy as np
import cv2

__author__ = "Abarajithan G"
__copyright__ = "Copyright 2020"
__credits__ = ["Abarajithan G"]
__version__ = "1.0.0"
__maintainer__ = "Abarajthan G"
__email__ = "abarajithan07@gmail.com"
__status__ = "Development"


class Drawing:

    @staticmethod
    def visual_debug(frame,
                     bboxes,
                     streamer,
                     config,
                     frame_name='Tracking'):

        frame = Drawing.draw_all(frame=frame,
                                bboxes=bboxes,
                                tracks=streamer.sensor.tracker.tracks,
                                counters=streamer.sensor.COUNTERS,
                                config=config)

        if config.SAVE_TRACKING_FRAMES:
            in_name = streamer.STREAM_NAME
            out_name = f"{config.LOG_PATH}debug_frames/{in_name}_{streamer.save_count}.jpg"
            cv2.imwrite(out_name, frame)

        if config.SAVE_TRACKING_VIDEO:
            streamer.video_writer.write(frame)

        if config.SHOW_TRACKING:
            cv2.imshow(frame_name, frame)
            cv2.waitKey(25)

        streamer.save_count += 1
        

    @staticmethod
    def draw_all(frame,
                 bboxes,
                 tracks,
                 counters,
                 config):

        frame = cv2.resize(frame, (config.W_SHOW, config.H_SHOW))

        frame = Drawing.draw_tracking_reigion(frame=frame,config=config)

        frame = Drawing.draw_counters(frame=frame, counters=counters,config=config)

        frame = Drawing.draw_tracking(frame=frame,
                                      tracks=tracks,
                                      config=config)

        if config.SHOW_DETECTIONS:
            frame = Drawing.draw_detections(frame=frame,
                                            bboxes=bboxes,
                                            config=config)

        frame = Drawing.draw_counted_boxes(frame=frame,tracks=tracks,config=config)

        return frame

    @staticmethod
    def draw_counters(frame, counters, config):

        WH = np.array([config.W_SHOW,config.H_SHOW])

        for counter in counters:
            
            count_p1 = counter.count_line[0]*WH
            count_p2 = counter.count_line[1]*WH
            exit_p1 = counter.exit_line[0]*WH
            exit_p2 = counter.exit_line[1]*WH
            speed_p1 = counter.speed_line[0]*WH
            speed_p2 = counter.speed_line[1]*WH

            out_count_pc = (count_p1 + count_p2)/2
            out_count_len = np.sqrt(np.sum((count_p1-count_p2)**2))
            flow_offset_d = out_count_len/8
            out_flow_p1, out_flow_p2 = Drawing.get_offset_points(out_count_pc, counter.flow_g, flow_offset_d)

            frame = cv2.line(frame, tuple(np.int32(count_p1)),tuple(np.int32(count_p2)), config.COLOR_COUNT_LINE, config.LINE_THICKNESS*2)
            frame = cv2.line(frame, tuple(np.int32(exit_p1)),tuple(np.int32(exit_p2)), config.COLOR_EXIT_LINE, config.LINE_THICKNESS*2)
            frame = cv2.line(frame, tuple(np.int32(speed_p1)),tuple(np.int32(speed_p2)), config.COLOR_SPEED_LINE, config.LINE_THICKNESS*2)
            frame = cv2.arrowedLine(frame, tuple(np.int32(out_flow_p1)),tuple(np.int32(out_flow_p2)), config.COLOR_FLOW_LINE, config.LINE_THICKNESS*2)

            frame = cv2.line(frame, tuple(np.int32(count_p1)),tuple(np.int32(exit_p1)), config.COLOR_CONNECTING_LINE, config.LINE_THICKNESS*2)
            frame = cv2.line(frame, tuple(np.int32(count_p2)),tuple(np.int32(exit_p2)), config.COLOR_CONNECTING_LINE, config.LINE_THICKNESS*2)
   
        return frame

    @staticmethod
    def draw_tracking_reigion(frame,config):

        WH = np.array([config.W_SHOW,config.H_SHOW])

        p1 = tuple(np.int32(config.TRACKING_REIGION[0]*WH))
        p3 = tuple(np.int32(config.TRACKING_REIGION[1]*WH))
        p2 = (p1[0],p3[1])
        p4 = (p3[0],p1[1])

        frame = cv2.line(frame, p1,p2, (0,0,0), config.LINE_THICKNESS)
        frame = cv2.line(frame, p2,p3, (0,0,0), config.LINE_THICKNESS)
        frame = cv2.line(frame, p3,p4, (0,0,0), config.LINE_THICKNESS)
        frame = cv2.line(frame, p4,p1, (0,0,0), config.LINE_THICKNESS)

        return frame


    @staticmethod
    def draw_counted_boxes(frame,tracks,config):
        for track in tracks:
            if track.is_counted:
                info = track.counted_info
                '''
                Show counted boxes in blue, with info
                '''
                text = f"{info['type']} {info['counter']}, {info['time_headway_s']:.1f}s"

                if track.counted_info['speed_kmph'] != 0:
                    text += f", {track.counted_info['speed_kmph']} kmph"
                
                Drawing.draw_bbox(frame,
                                    bbox=track.bbox,
                                    im_width=config.W_SHOW,
                                    im_height=config.H_SHOW,
                                    color=config.COLOR_BBOX_COUNTED,
                                    thickness=config.LINE_THICKNESS*2,
                                    text=text)
        return frame

    @staticmethod
    def draw_tracking(frame, tracks, config):
        WH = np.array([config.W_SHOW,config.H_SHOW])

        for track in tracks:
            if len(track.archive):
                if config.SHOW_TRACK:
                    
                    if config.SHOW_BBOX_PREDICTED:
                        Drawing.draw_bbox(frame,
                                        bbox=track.predicted_bbox,
                                        im_width=config.W_SHOW,
                                        im_height=config.H_SHOW,
                                        color=config.COLOR_BBOX_PREDICTED,
                                        thickness=config.LINE_THICKNESS)

                    if track.miss_count:
                        COLOR_TRACK = config.COLOR_TRACK_BROKEN
                    else:
                        COLOR_TRACK = config.COLOR_TRACK

                    for i in range(len(track.archive)):
                        if i != len(track.archive)-1:
                            c1 = tuple((track.archive[i  ] * WH).astype(np.int32))
                            c2 = tuple((track.archive[i+1] * WH).astype(np.int32))
                            cv2.line(frame, c1, c2, COLOR_TRACK, 2)

        return frame

    @staticmethod
    def draw_detections(frame, bboxes, config):
        for bbox in bboxes:
            text = config.LABELS[bbox.get_label()] + ' ' + \
                '{:.2f}'.format(bbox.c)

            Drawing.draw_bbox(frame,
                              bbox=bbox,
                              im_width=config.W_SHOW,
                              im_height=config.H_SHOW,
                              color=config.COLOR_BBOX_DETECTED,
                              text=text,
                              thickness=config.LINE_THICKNESS)
        return frame

    @staticmethod
    def draw_bbox(frame,
                  bbox,
                  im_width,
                  im_height,
                  color,
                  thickness,
                  text=''):

        xmin = int(bbox.xmin * im_width)
        ymin = int(bbox.ymin * im_height)
        xmax = int(bbox.xmax * im_width)
        ymax = int(bbox.ymax * im_height)

        cv2.rectangle(frame,
                      (xmin, ymin),
                      (xmax, ymax),
                      color,
                      thickness)

        cv2.putText(frame,
                    text,
                    (xmin, ymin - 13),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1e-3 * im_height,
                    color,
                    thickness//2)

        x, y = bbox.proj_point[0:2]

        cv2.circle(frame,
                   (int(x*im_width), int(y*im_height)),
                   radius=0,
                   color=color,
                   thickness=thickness)

    @staticmethod
    def get_offset_points(point_in, line_g, offset_d):
        line_g_r = np.sqrt(np.sum(line_g**2))
        line_cos =  line_g[1]/line_g_r
        line_sin = -line_g[0]/line_g_r

        offset_x = offset_d * line_cos
        offset_y = offset_d * line_sin

        offset = np.array([offset_x,offset_y])

        p1_raw = point_in[:2] + offset
        p2_raw = point_in[:2] - offset

        return p1_raw, p2_raw

