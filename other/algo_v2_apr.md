## New Algorithm

for frame:
  bboxes = predict(frame)

  sensor.tracker.track(bboxes,frame)
    for track in self.tracks:
      bbox = get_best_bbox(track,bboxes)
      if bbox_found:
        track.update(bbox):
          update predicted_box, conf, label
        bboxes.remove(bbox)
        <!-- if handle_double(track):
            for left_track in tracks_leaving:
              if iou(track,left_track) > double_thres
                remove(track), return True
          continue -->
        <!-- handle_leaving(track):
          if not any_corner_outside_count_lines:
            return
          lane_i = lane with lines between which proj point is
          if not lane_i in counting_line's lanes:
            return
          track,leaving_lane_i = lane_i
          tracks_leaving += [track]
          tracks.remove(track) -->
      else:
        handle_broken(track):
          if track.miss_count > thres:
            tracks.remove(track)
          else:
            tracks.miss_count += 1
    create_tracks(bboxes,frame):
      for bbox in bboxes:
        check min_confidence
        check_all_four_corners_inside_tracking_region
        <!-- check_proj_point_inside_any_lane -->
        tracks += track(bbox)

  sensor.measure():
    <!-- for track in tracks_leaving:
      hold_for_few_frames
      else:
        do_per_vehicle(track):
          get_speed_kmph(track)
          get_prev_vehile(track,lane)
          get_time_headway(track,lane)
          get_space_headway(track,lane) -->
    for track in tracks:
      if track.has_left: continue
      get_line_crossings()
      for counter:
        if cross_speed: track.log_speed += (counter_id,i_frame)
        if cross_enter: track.log_enter += (counter_id,i_frame)
        if cross_exit:
          if counter_id in track.log_enter:
            track.has_left = True
            {
              speed,
              prev_vehicle_label,
              time_headway,
              space_headway
            )
