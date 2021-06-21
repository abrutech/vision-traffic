'''
Helper class for visual debugging (drawing boxes, tracks, lanes on the frame)
'''

import numpy as np
import cv2
import random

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

        frame = cv2.resize(frame, tuple(config.WH_SHOW))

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

        def get_perp(p2,p1):
            pc = (np.array(p1) + np.array(p2))/2
            line = np.cross(np.array([*p1,1]),np.array([*p2,1]))
            # perp_g = np.array([-line[1],line[0]])
            perp_g = np.array([line[0],line[1]])
            perp_g /= np.linalg.norm(perp_g)
            return pc, pc + 5*perp_g

        for counter in counters:
            
            count_p1 = counter.count_line[0]*config.WH_SHOW
            count_p2 = counter.count_line[1]*config.WH_SHOW
            exit_p1 = counter.exit_line[0]*config.WH_SHOW
            exit_p2 = counter.exit_line[1]*config.WH_SHOW
            speed_p1 = counter.speed_line[0]*config.WH_SHOW
            speed_p2 = counter.speed_line[1]*config.WH_SHOW

            frame = cv2.line(frame, tuple(np.int32(count_p1)),tuple(np.int32(count_p2)), config.COLOR_COUNT_LINE, config.LINE_THICKNESS*2)
            count_perp = get_perp(count_p1, count_p2)
            frame = cv2.arrowedLine(frame, tuple(np.int32(count_perp[0])),tuple(np.int32(count_perp[1])), config.COLOR_COUNT_LINE, config.LINE_THICKNESS*2, tipLength=2)

            frame = cv2.line(frame, tuple(np.int32(exit_p1)),tuple(np.int32(exit_p2)), config.COLOR_EXIT_LINE, config.LINE_THICKNESS*2)
            exit_perp = get_perp(exit_p1, exit_p2)
            frame = cv2.arrowedLine(frame, tuple(np.int32(exit_perp[0])),tuple(np.int32(exit_perp[1])), config.COLOR_EXIT_LINE, config.LINE_THICKNESS*2, tipLength=2)
            
            frame = cv2.line(frame, tuple(np.int32(speed_p1)),tuple(np.int32(speed_p2)), config.COLOR_SPEED_LINE, config.LINE_THICKNESS*2)
            speed_perp = get_perp(speed_p1, speed_p2)
            frame = cv2.arrowedLine(frame, tuple(np.int32(speed_perp[0])),tuple(np.int32(speed_perp[1])), config.COLOR_SPEED_LINE, config.LINE_THICKNESS*2, tipLength=2)

            frame = cv2.line(frame, tuple(np.int32(count_p1)),tuple(np.int32(exit_p1)), config.COLOR_CONNECTING_LINE, config.LINE_THICKNESS*2)
            frame = cv2.line(frame, tuple(np.int32(count_p2)),tuple(np.int32(exit_p2)), config.COLOR_CONNECTING_LINE, config.LINE_THICKNESS*2)
   
        return frame

    @staticmethod
    def draw_tracking_reigion(frame,config):
        p1 = tuple(np.int32(config.TRACKING_REIGION[0]*config.WH_SHOW))
        p2 = tuple(np.int32(config.TRACKING_REIGION[1]*config.WH_SHOW))

        frame = cv2.rectangle(frame,p1,p2,(0,0,0), config.LINE_THICKNESS)

        return frame


    @staticmethod
    def draw_counted_boxes(frame,tracks,config):
        for track in tracks:
            if len(track.log_exit_list):
                info = track.counted_info
                '''
                Show counted boxes in blue, with info
                '''
                text = f"{info['type']} {info['counter']}, {info['time_headway_s']:.1f}s, {info['space_headway_m']:.1f}m"

                if track.counted_info['speed_kmph'] != 0:
                    text += f", {track.counted_info['speed_kmph']} kmph"
                
                Drawing.draw_bbox(frame,
                                    bbox=track.bbox,
                                    im_wh = config.WH_SHOW,
                                    color=config.COLOR_BBOX_COUNTED,
                                    thickness=config.LINE_THICKNESS,
                                    text=text)
        return frame

    @staticmethod
    def draw_tracking(frame, tracks, config):
        for track in tracks:
            if len(track.archive):
                if config.SHOW_TRACK:
                    
                    if config.SHOW_BBOX_PREDICTED:
                        Drawing.draw_bbox(frame,
                                        bbox=track.predicted_bbox,
                                        im_wh = config.WH_SHOW,
                                        color=config.COLOR_BBOX_PREDICTED,
                                        thickness=config.LINE_THICKNESS)

                    if track.miss_count:
                        COLOR_TRACK = config.COLOR_TRACK_BROKEN
                    else:
                        COLOR_TRACK = config.COLOR_TRACK

                    points = (np.array(track.archive)*config.WH_SHOW).astype(np.int32)
                    points = np.expand_dims(points,1)

                    frame = cv2.polylines(frame, pts=[points], isClosed=False, color=COLOR_TRACK, thickness=2)

        return frame

    @staticmethod
    def draw_detections(frame, bboxes, config):
        for bbox in bboxes:
            text = f"{config.LABELS[bbox.label_i].split(':')[0]} {bbox.conf:.2f}"

            Drawing.draw_bbox(frame,
                              bbox=bbox,
                              im_wh = config.WH_SHOW,
                              color=config.COLOR_BBOX_DETECTED,
                              text=text,
                              thickness=config.LINE_THICKNESS)
        return frame

    @staticmethod
    def draw_bbox(frame, bbox, im_wh, color=None, text=None, thickness=3):

        two_points = (bbox.two_points * im_wh[None,:]).astype(np.int32)

        line_t = thickness or round(0.002 * (frame.shape[0] + frame.shape[1]) / 2) + 1  # line/font thickness
        color = color or [random.randint(0, 255) for _ in range(3)]
        c1, c2 = (int(two_points[0,0]), int(two_points[0,1])), (int(two_points[1,0]), int(two_points[1,1]))
        cv2.rectangle(frame, c1, c2, color, thickness=line_t, lineType=cv2.LINE_AA)

        cv2.circle(frame,
                   tuple((bbox.point*im_wh).astype(np.int32)),
                   radius=0,
                   color=color,
                   thickness=thickness)
                   
        if text:
            font_t = max(line_t - 1, 1)
            t_size = cv2.getTextSize(text, 0, fontScale=line_t / 3, thickness=font_t)[0]
            c2 = c1[0] + t_size[0], c1[1] - t_size[1] - 3
            cv2.rectangle(frame, c1, c2, color, -1, cv2.LINE_AA)  # filled
            cv2.putText(frame, text, (c1[0], c1[1] - 2), 0, line_t / 3, [255, 255, 255], thickness=font_t, lineType=cv2.LINE_AA)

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

