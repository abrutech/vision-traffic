'''
Helper class for visual debugging (drawing boxes, tracks, lanes on the frame)
'''

import numpy as np
import cv2
import logging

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
                     tracks_leaving,
                     sensor,
                     video_writer,
                     config,
                     frame_name='Tracking'):

        if not __debug__:
            return

        frame, warped_frame = Drawing.draw_all(frame=frame,
                                               bboxes=bboxes,
                                               tracks=tracks,
                                               tracks_leaving=tracks_leaving,
                                               sensor=sensor,
                                               config=config)

        if config.SAVE_TRACKING_FRAMES:
            in_name = sensor.streamer.STREAM_NAME
            out_name = f"{config.LOG_PATH}debug_frames/{in_name}_{sensor.streamer.save_count}.jpg"
            cv2.imwrite(out_name, frame)

        if config.SAVE_WARPED_FRAMES and warped_frame is not None:
            in_name = sensor.streamer.STREAM_NAME
            out_name = f"{config.LOG_PATH}warped_frames/{in_name}_{sensor.streamer.save_count}.jpg"
            cv2.imwrite(out_name, warped_frame)

        if config.SAVE_TRACKING_VIDEO:
            video_writer.write(frame)

        if config.SHOW_TRACKING:
            cv2.imshow(frame_name, frame)
            cv2.waitKey(25)

        sensor.streamer.save_count += 1

    @staticmethod
    def draw_all(frame,
                 bboxes,
                 tracks,
                 tracks_leaving,
                 sensor,
                 config):

        frame = cv2.resize(frame, (config.W_SHOW, config.H_SHOW))

        frame = Drawing.draw_counted_vehicles(frame=frame,
                                              tracks_leaving=tracks_leaving,
                                              LANE_LABELS=sensor.LANE_LABELS,
                                              config=config)
        frame = Drawing.draw_tracking(frame=frame,
                                      tracks=tracks,
                                      config=config)

        if config.SHOW_COUNTING_LINES:
            frame = Drawing.draw_counting_lines(frame=frame,
                                                PROJ_COUNTING_LINES=sensor.PROJ_COUNTING_LINES,
                                                PROJ_START_TRACK_LINES=sensor.PROJ_START_TRACK_LINES,
                                                config=config)

        if config.SHOW_LANES:
            frame = Drawing.draw_lanes(frame=frame,
                                       PROJ_LANE_LINES=sensor.PROJ_LANE_LINES,
                                       config=config)

        if config.SHOW_DETECTIONS:
            frame = Drawing.draw_detections(frame=frame,
                                            bboxes=bboxes,
                                            config=config)

        warped_frame = None
        if sensor.IS_MAPPING:
            frame, warped_frame = Drawing.draw_mapping(frame=frame,
                                                       points_in=sensor.POINTS_IN,
                                                       im_width=config.W_SHOW,
                                                       im_height=config.H_SHOW,
                                                       warp_matrix=sensor.WARP_MATRIX,
                                                       warped_width=sensor.W_WARPED,
                                                       warped_height=sensor.H_WARPED,
                                                       config=config)

        return frame, warped_frame

    @staticmethod
    def draw_counting_lines(frame, PROJ_COUNTING_LINES, PROJ_START_TRACK_LINES, config):
        for proj_line in PROJ_COUNTING_LINES:
            Drawing.draw_proj_line(frame=frame,
                                   proj_line=proj_line,
                                   im_width=config.W_SHOW,
                                   im_height=config.H_SHOW,
                                   color=config.COLOR_COUNTING_LINES,
                                   thickness=config.LINE_THICKNESS)

        for proj_line in PROJ_START_TRACK_LINES:
            Drawing.draw_proj_line(frame=frame,
                                   proj_line=proj_line,
                                   im_width=config.W_SHOW,
                                   im_height=config.H_SHOW,
                                   color=config.COLOR_START_TRACKING_LINES,
                                   thickness=config.LINE_THICKNESS)
        return frame

    @staticmethod
    def draw_lanes(frame, PROJ_LANE_LINES, config):
        for lane_lines in PROJ_LANE_LINES:
            for proj_line in lane_lines:
                Drawing.draw_proj_line(frame=frame,
                                       proj_line=proj_line,
                                       im_width=config.W_SHOW,
                                       im_height=config.H_SHOW,
                                       color=config.COLOR_LANES,
                                       thickness=config.LINE_THICKNESS)
        return frame

    @staticmethod
    def draw_counted_vehicles(frame, tracks_leaving, LANE_LABELS, config):
        for track in tracks_leaving:
            if len(track.archive):
                '''
                GHOST BOXES (White)
                '''
                text = f"{config.LABELS[track.label_i]} {LANE_LABELS[track.leaving_lane_i]}, {track.time_headway_s:.1f}s"

                if track.velocity_kmph != 0:
                    text += f" {track.velocity_kmph} kmph"

                if config.SHOW_BBOX_GHOST:
                    if track.left_count > 0:
                        Drawing.draw_bbox(frame,
                                          bbox=track.archive[-1],
                                          im_width=config.W_SHOW,
                                          im_height=config.H_SHOW,
                                          color=(255, 255, 255),
                                          thickness=config.LINE_THICKNESS*2,
                                          text=text)
                        continue
                '''
                LEAVING TRACKS
                '''
                if config.SHOW_BBOX_LEAVING:
                    Drawing.draw_bbox(frame,
                                      bbox=track.archive[-1],
                                      im_width=config.W_SHOW,
                                      im_height=config.H_SHOW,
                                      color=config.COLOR_BBOX_COUNTED,
                                      thickness=config.LINE_THICKNESS*2,
                                      text=text)
                    if config.SHOW_TRACK:
                        for i in range(len(track.archive)):
                            if i != len(track.archive)-1:
                                c1 = Drawing.get_b_center(track.archive[i],
                                                          im_width=config.W_SHOW,
                                                          im_height=config.H_SHOW,
                                                          config=config)
                                c2 = Drawing.get_b_center(track.archive[i+1],
                                                          im_width=config.W_SHOW,
                                                          im_height=config.H_SHOW,
                                                          config=config)
                                cv2.line(frame,
                                         c1, c2,
                                         config.COLOR_BBOX_COUNTED,
                                         config.LINE_THICKNESS*2)
        return frame

    @staticmethod
    def draw_tracking(frame, tracks, config):
        for track in tracks:
            if len(track.archive):
                if config.SHOW_TRACK:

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
                            c1 = Drawing.get_b_center(track.archive[i],
                                                      im_width=config.W_SHOW,
                                                      im_height=config.H_SHOW,
                                                      config=config)
                            c2 = Drawing.get_b_center(track.archive[i+1],
                                                      im_width=config.W_SHOW,
                                                      im_height=config.H_SHOW,
                                                      config=config)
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
    def draw_mapping(frame, points_in, im_width, im_height, warp_matrix, warped_width, warped_height, config):

        warped_frame = cv2.warpPerspective(frame, warp_matrix,
                                           (warped_width, warped_height))

        '''
        Draw quadrangle on frame
        '''
        points = points_in * np.array([im_width, im_height])
        points = points.astype(np.int32).reshape((-1, 1, 2))

        cv2.polylines(img=frame,
                      pts=[points],
                      isClosed=True,
                      color=(153, 153, 255),
                      thickness=2)

        return frame, warped_frame

    @staticmethod
    def get_b_center(bbox,
                     im_width,
                     im_height,
                     config):
        x, y = bbox.proj_point[0:2]
        x = int(x * im_width)
        y = int(y * im_height)
        return x, y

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
    def draw_proj_line(frame,
                       proj_line,
                       im_width,
                       im_height,
                       color,
                       thickness):

        a, b, c = proj_line

        '''
        Handle horizontal and vertical lines
        '''

        if a == 0:
            p1 = (0, -c/b)
            p2 = (1, -c/b)
        elif b == 0:
            p1 = (-c/a, 0)
            p2 = (-c/a, 1)
        else:              # default: set x,y = 0
            p1 = (0, -c/b)
            p2 = (-c/a, 0)

        '''
        Handle lines with negative intercepts
        '''

        if p1[1] < 0:  # was obtained by setting x=0. Hence set x=1
            p1 = (1, -(c+a)/b)

        if p2[0] < 0:  # was obtained by setting y=0. Hence set y=1
            p2 = (-(c+b)/a, 1)

        p1 = (int(p1[0] * im_width), int(p1[1] * im_height))
        p2 = (int(p2[0] * im_width), int(p2[1] * im_height))

        cv2.line(frame,
                 p1,
                 p2,
                 color=color,
                 thickness=thickness)
