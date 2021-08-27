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
                     tracks,
                     counters,
                     stream_label,
                     video_writer,
                     save_count,
                     config,
                     frame_name='Tracking'):

        frame = Drawing.draw_all(frame=frame,
                                bboxes=bboxes,
                                tracks=tracks,
                                counters=counters,
                                size_wh=np.array(config.WH_SHOW),
                                line_thickness=config.LINE_THICKNESS,
                                config=config)

        if config.SAVE_TRACKING_FRAMES:
            out_name = f"{config.LOG_DIR_WINDOWS}debug_frames/{stream_label}_{save_count}.jpg"
            cv2.imwrite(out_name, frame)

        if config.SAVE_TRACKING_VIDEO:
            video_writer.write(frame)

        if config.SHOW_TRACKING:
            cv2.imshow(frame_name, frame)
            cv2.waitKey(25)


    @staticmethod
    def draw_all(frame,
                 bboxes,
                 tracks,
                 counters,
                 size_wh,
                 line_thickness,
                 config):

        frame = cv2.resize(frame, tuple(size_wh))

        frame = Drawing.draw_tracking_region(frame=frame,
                                             size_wh=size_wh,
                                             line_thickness=line_thickness,
                                             config=config)

        frame = Drawing.draw_counters(frame=frame, 
                                      counters=counters,
                                      size_wh=size_wh,
                                      line_thickness=line_thickness,
                                      config=config)

        frame = Drawing.draw_tracking(frame=frame,
                                      tracks=tracks,
                                      size_wh=size_wh,
                                      line_thickness=line_thickness,
                                      config=config)

        if config.SHOW_DETECTIONS:
            frame = Drawing.draw_detections(frame=frame,
                                            bboxes=bboxes,
                                            size_wh=size_wh,
                                            line_thickness=line_thickness,
                                            config=config)

        frame = Drawing.draw_counted_boxes(frame=frame,
                                           tracks=tracks,
                                           size_wh=size_wh,
                                           line_thickness=line_thickness,
                                           config=config)

        return frame

    @staticmethod
    def draw_counters(frame, counters, size_wh, line_thickness, config):

        def get_triangle(p1, p2, size):
            pc = (np.array(p2) + np.array(p1))/2

            line = np.cross(np.array([*p2,1]),np.array([*p1,1]))
            line_g = np.array([-line[1],line[0]])
            line_g /= np.linalg.norm(line_g)

            pA = pc + size * line_g
            pB = pc - size * line_g

            perp_g = np.array([line[0],line[1]])
            perp_g /= np.linalg.norm(perp_g)
            pC = pc + size * perp_g

            return pA, pB, pC

        def draw_counter_line(frame, p1p2, WH, color, thickness):
            p1 = p1p2[0]*WH
            p2 = p1p2[1]*WH
            frame = cv2.line(frame, tuple(np.int32(p1)),tuple(np.int32(p2)), color, thickness, cv2.LINE_AA)

            triangle = np.array([get_triangle(p1,p2,thickness*3)])
            triangle = (triangle).astype(np.int)            
            cv2.fillPoly(frame, pts = [triangle], color=color)

            return frame

        for counter in counters:
            
            if counter.frames_after_count:
                counter.frames_after_count -= 1
                color_count_line = config.COLOR_COUNT_LINE_COUNTED
                color_exit_line = config.COLOR_EXIT_LINE_COUNTED
                color_speed_line = config.COLOR_SPEED_LINE_COUNTED
                thickness = line_thickness*4
            else:
                color_count_line = config.COLOR_COUNT_LINE
                color_exit_line = config.COLOR_EXIT_LINE
                color_speed_line = config.COLOR_SPEED_LINE
                thickness = line_thickness*2

            frame = draw_counter_line(frame, counter.count_line, size_wh, color_count_line, thickness)
            frame = draw_counter_line(frame, counter.exit_line,  size_wh, color_exit_line,  thickness)
            
            if counter.is_speed:
                frame = draw_counter_line(frame, counter.speed_line, size_wh, color_speed_line, thickness)

        return frame

    @staticmethod
    def draw_tracking_region(frame,size_wh,line_thickness,config):

        p1 = tuple(np.int32(config.TRACKING_REGION[0]*size_wh))
        p2 = tuple(np.int32(config.TRACKING_REGION[1]*size_wh))

        frame = cv2.rectangle(frame,p1,p2,(0,0,0), line_thickness)

        return frame


    @staticmethod
    def draw_counted_boxes(frame,tracks,size_wh,line_thickness,config):
        for track in tracks:
            if len(track.log_exit_list):
                info = track.counted_info
                '''
                Show counted boxes in blue, with info
                '''
                text = f"{info['vehicle_class']} {info['counter']}, {info['time_headway_s']:.1f}s, {info['space_headway_m']:.1f}m"

                if track.counted_info['speed_kmph'] != 0:
                    text += f", {track.counted_info['speed_kmph']} kmph"
                
                Drawing.draw_bbox(frame,
                                    bbox=track.bbox,
                                    im_wh = size_wh,
                                    color=config.COLOR_BBOX_COUNTED,
                                    thickness=line_thickness,
                                    text=text)
        return frame

    @staticmethod
    def draw_tracking(frame, tracks, size_wh, line_thickness, config):
        for track in tracks:
            if len(track.archive):
                if config.SHOW_TRACK:
                    
                    if config.SHOW_BBOX_PREDICTED:
                        Drawing.draw_bbox(frame,
                                        bbox=track.predicted_bbox,
                                        im_wh = size_wh,
                                        color=config.COLOR_BBOX_PREDICTED,
                                        thickness=line_thickness)

                    if track.miss_count:
                        COLOR_TRACK = config.COLOR_TRACK_BROKEN
                        thickness = 1
                    else:
                        COLOR_TRACK = config.COLOR_TRACK
                        thickness = 2

                    points = (np.array(track.archive)*size_wh).astype(np.int32)
                    points = np.expand_dims(points,1)

                    frame = cv2.polylines(frame, pts=[points], isClosed=False, color=COLOR_TRACK, thickness=thickness, lineType=cv2.LINE_AA)

        return frame

    @staticmethod
    def draw_detections(frame, bboxes, size_wh, line_thickness, config):
        for bbox in bboxes:
            text = f"{config.LABELS[bbox.label_i].split(':')[0]} {bbox.conf:.2f}"

            Drawing.draw_bbox(frame,
                              bbox=bbox,
                              im_wh = size_wh,
                              color=config.COLOR_BBOX_DETECTED,
                              text=text,
                              thickness=line_thickness)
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

