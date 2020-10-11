def delete_bbox(p):
    global bbox

    if p == 0:          # No elements in list
        return
    elif p.prev == 0:    # First element
        p.next.prev = 0
        bbox = p.next
    elif p.next == 0:    # Last element
        p.prev.next = 0
    else:
        p.prev.next = p.next
        p.next.prev = p.prev
    del(p)


def add_bbox(p):
    '''
    New boxes are added to the top of the list.
    '''
    global bbox

    p.prev = 0
    p.next = bbox
    if bbox:
        bbox.prev = p
    bbox = p


def bboxes_to_linked_list(bboxes):
    global bbox
    bbox = 0
    for b in bboxes:
        add_bbox(
            c_BoundBox(
                xmin=b.xmin,
                xmax=b.xmax,
                ymin=b.ymin,
                ymax=b.ymax,
                label=b.label,
                score=b.score)
        )


def linked_list_to_bboxes():
    bboxes = []
    global bbox

    p = bbox
    while(p):
        bboxes += [BoundBox(xmin=p.xmin,
                            xmax=p.xmax,
                            ymin=p.ymin,
                            ymax=p.ymax,
                            label=p.label,
                            score=p.score)]
        p = p.next
    return bboxes


def print_bboxes(boxes_list):
    print("\nxmin\tymin\txmax\tymax\tlabel\tscore")
    for bbox in reversed(boxes_list):
        print(
            f"{bbox.xmin:.3f}\t{bbox.ymin:.3f}\t{bbox.xmax:.3f}\t{bbox.ymax:.3f}\t{bbox.label}\t{bbox.score:.3f}")


def bboxes_to_tracks(boxes_list, compile=False, num_limit=10000):
    boxes_array = bboxes_to_array(boxes_list)

    out_data = interface(fn_name='test_bboxes_to_tracks_c',
                         in_data=boxes_array,
                         num_limit=num_limit,
                         compile=compile)

    tracks = array_to_tracks(out_data)
    print_tracks(tracks)

    return tracks


def get_interval_overlap(a1, a2, b1, b2):
    if b1 < a1:
        if b2 < a1:
            return 0
        else:
            return min(a2, b2) - a1
    else:
        if a2 < b1:
            return 0
        else:
            return min(a2, b2) - b1


def get_iou(bbox, track):

    intersect_w = get_interval_overlap(
        bbox.xmin, bbox.xmax, track.xmin_upd, track.xmax_upd)
    intersect_h = get_interval_overlap(
        bbox.ymin, bbox.ymax, track.ymin_upd, track.ymax_upd)

    intersect = intersect_w * intersect_h

    w1, h1 = bbox.xmax-bbox.xmin, bbox.ymax-bbox.ymin
    w2, h2 = track.xmax_upd-track.xmin_upd, track.ymax_upd-track.ymin_upd

    union = w1*h1 + w2*h2 - intersect

    return float(intersect) / union


def test_iou():
    a = [5, 6, 15, 19, 0, 4, 10, 12]

    b = BoundBox(xmin=a[0],
                 ymin=a[1],
                 xmax=a[2],
                 ymax=a[3])

    t = Track(xmin_upd=a[4],
              ymin_upd=a[5],
              xmax_upd=a[6],
              ymax_upd=a[7])

    iou_py = get_iou(b, t)

    out_data = interface('test_get_iou', a)

    print("Out", a, iou_py, out_data)


def test_bbox_to_track_c():
    boxes_list = pickle.load(open('boxes_list.pickle', 'rb'))
    bboxes_to_tracks(boxes_list, True)


class Full_Track:
    def __init__(self, id_, c):
        self.id = id_
        self.centers = [c]


class Tracker_Py:
    def __init__(self, H=384, W=384):
        self.tracks_archive = []
        self.bboxes_new = []
        self.tracks_list = []
        # self.full_tracks = []
        self.leaving_boxes = []

        self.Y_MIN_RATIO = 1/3
        self.Y_MAX_START_RATIO = 12/16
        self.X_MAX_START_RATIO = 14/16
        self.Y_MAX_END_RATIO = 31/32
        self.X_MAX_END_RATIO = 31/32
        self.IOU_TRACKING_THRESHOLD = 0.3
        self.START_TRACK_THRESHOLD = 0.3
        self.REMOVE_AFTER_FRAMES = 5
        self.BBOX_ENLARGE_RATIO = 0.3
        self.SPEED_FACTOR = 1

        self.H = H
        self.W = W

        self.LANE_X_LIMITS = [11/W, 121/W]  # normalized to 1
        self.R = 0
        self.C = 1
        self.L = 2
        self.lane_count = [0, 0, 0]  # r,c,l - camera's view
        self.next_id = 0

    def track(self, bboxes_list):
        print("len_tracks: ", len(self.tracks_list))
        for track in self.tracks_list:
            if track.counted:
                self.tracks_list.remove(track)
                continue

            bbox_best = None
            iou_best = self.IOU_TRACKING_THRESHOLD

            for bbox in bboxes_list:
                if bbox.ymax < self.Y_MIN_RATIO:
                    bboxes_list.remove(bbox)
                    continue

                iou = get_iou(bbox, track)
                # print('iou all: ', iou)
                if iou > iou_best:
                    iou_best = iou
                    bbox_best = bbox
            if bbox_best == None:
                if track.miss > self.REMOVE_AFTER_FRAMES:
                    self.tracks_list.remove(track)
                    continue
                else:
                    track.miss += 1
                    if track.num_frames != 1:
                        track.xmin_upd += track.delta_x
                        track.ymin_upd += track.delta_y
                        track.xmax_upd += track.delta_x
                        track.ymax_upd += track.delta_y
            else:
                print("updating track")

                print(iou_best)
                print("xmin: ", int(self.W*bbox_best.xmin),
                      int(self.W*track.xmin_upd))
                print("xmax: ", int(self.W*bbox_best.xmax),
                      int(self.W*track.xmax_upd))
                print("ymin: ", int(self.H*bbox_best.ymin),
                      int(self.H*track.ymin_upd))
                print("ymax: ", int(self.H*bbox_best.ymax),
                      int(self.H*track.ymax_upd))

                # update track
                x_t = (track.xmin_upd + track.xmax_upd)/2 - track.delta_x
                y_t = (track.ymin_upd + track.ymax_upd)/2 - track.delta_y
                x_b = (bbox_best.xmin + bbox_best.xmax)/2
                y_b = (bbox_best.ymin + bbox_best.ymax)/2

                track.delta_x = (x_b - x_t)  # *self.SPEED_FACTOR
                track.delta_y = (y_b - y_t)  # *self.SPEED_FACTOR

                track.xmin_upd = bbox_best.xmin + track.delta_x
                track.ymin_upd = bbox_best.ymin + track.delta_y
                track.xmax_upd = bbox_best.xmax + track.delta_x
                track.ymax_upd = bbox_best.ymax + track.delta_y

                track.num_frames += 1
                track.sum_scores[bbox_best.label] += bbox_best.score
                track.label = bbox_best.label

                bboxes_list.remove(bbox_best)  # delete bbox

            # Check if track should be counted
            xmin = track.xmin_upd - track.delta_x
            xmax = track.xmax_upd - track.delta_x
            ymax = track.ymax_upd - track.delta_y
            x = (xmin + xmax)/2

            is_vehicle_gone = ymax > self.Y_MAX_END_RATIO or xmax > self.X_MAX_END_RATIO
            if is_vehicle_gone:
                # x in [x_max_end,edge] => Left
                if x > self.X_MAX_END_RATIO:
                    self.lane_count[self.L] += 1
                # x in [x_lim_max,edge] => Left
                elif x > self.LANE_X_LIMITS[1]:
                    self.lane_count[self.L] += 1
                # x in [x_lim_min,x_lim_max] => Center
                elif x > self.LANE_X_LIMITS[0]:
                    self.lane_count[self.C] += 1
                # x in [-inf,x_lim_min] => Right
                else:
                    self.lane_count[self.R] += 1

                # '''
                # Get the best label and calculate overall score
                # '''
                # sum_score_i = 0
                # sum_all = 0
                # max_sum_score = 0
                # best_label = -1
                # for i in range(NUM_CLASSES):
                #     sum_score_i = track.sum_scores[i]
                #     sum_all += sum_score_i
                #     if sum_score_i > max_sum_score:
                #         max_sum_score = sum_score_i
                #         best_label = i

                # track.score = max_sum_score / sum_all
                # track.label = best_label

                track.counted = 1  # mark track for delete

        for bbox in bboxes_list:  # unused bboxes
            if bbox.ymax < self.Y_MAX_START_RATIO and bbox.xmax < self.X_MAX_START_RATIO and bbox.score > self.START_TRACK_THRESHOLD:

                delta_x = 0
                delta_y = 0.5*(bbox.ymax - bbox.ymin)

                track = Track(
                    id=self.next_id,
                    delta_x=delta_x,
                    delta_y=delta_y,
                    miss=0,
                    label=-1,
                    counted=0,
                    xmin_upd=bbox.xmin + delta_x,
                    ymin_upd=bbox.ymin + delta_y,
                    xmax_upd=bbox.xmax + delta_x,
                    ymax_upd=bbox.ymax + delta_y,
                    xmin=bbox.xmin,
                    ymin=bbox.ymin,
                    xmax=bbox.xmax,
                    ymax=bbox.ymax,
                )
                self.next_id += 1
                self.tracks_list += [track]
            bboxes_list.remove(bbox)

        # print(bboxes_list)
        # print_tracks(self.tracks_list)

    def test_association(self, im1=cv2.imread('im/00464.jpg'), im2=cv2.imread('im/00475.jpg')):
        def get_center(bbox):
            return int(self.W*(bbox.xmin + bbox.xmax)/2), int(self.H*(bbox.ymin + bbox.ymax)/2)

        bboxes1 = yolo.predict(im1)
        id_ = 0

        for bbox in bboxes1:
            track = Track(id=id_,
                          delta_x=0,
                          delta_y=0,  # (bbox.ymax-bbox.ymin)/2,
                          miss=0,
                          label=bbox.label,
                          score=bbox.score,
                          counted=0,
                          num_frames=0,
                          xmin_upd=bbox.xmin,
                          ymin_upd=bbox.ymin,  # + (bbox.ymax-bbox.ymin)/2,
                          xmax_upd=bbox.xmax,
                          ymax_upd=bbox.ymax,  # + (bbox.ymax-bbox.ymin)/2,
                          xmin=bbox.xmin,
                          ymin=bbox.ymin,
                          xmax=bbox.xmax,
                          ymax=bbox.ymax)
            self.tracks_list += [track]
            id_ += 1

        bboxes2 = yolo.predict(im2)

        self.tracks_old = deepcopy(self.tracks_list)
        self.track(bboxes2)

        self.track_pairs = []

        for track_old in self.tracks_old:
            for track_new in self.tracks_list:
                if track_old.id == track_new.id:
                    self.track_pairs += [(track_old, track_new)]

        out_image = (im1.astype(np.float64)+im2.astype(np.float64))/2
        out_image = out_image.astype(np.uint8)
        for pair in self.track_pairs:
            bbox1, bbox2 = pair
            cv2.line(out_image,
                     get_center(bbox1),
                     get_center(bbox2), (0, 0, 255), 2)

        cv2.imshow('f', out_image)
        cv2.waitKey(0)

    def archive_tracks(self):
        for track in self.tracks_list:
            track.xmin = track.xmin_upd - track.delta_x
            track.ymin = track.ymin_upd - track.delta_y
            track.xmax = track.xmax_upd - track.delta_x
            track.ymax = track.ymax_upd - track.delta_y

            found = False
            for track_set in self.tracks_archive:
                if track.id == track_set[0].id:
                    found = True
                    track_set += [track]
                    if track.counted:
                        self.tracks_archive.remove(track_set)
                    break

            if not found:
                self.tracks_archive += [[track]]

            if track.counted:
                self.leaving_boxes += [track]

            elif track.miss == 0:
                self.bboxes_new += [track]

    def draw_debug(self, frame, LABELS=None):
        H, W, _ = frame.shape
        # draw horz
        bboxes = self.bboxes_new
        cv2.rectangle(frame,
                      (0, int(H*self.Y_MIN_RATIO)),
                      (int(W*self.X_MAX_END_RATIO),
                       int(H*self.Y_MAX_END_RATIO)),
                      (0, 0, 255), 1)
        # start box
        cv2.rectangle(frame,
                      (0, int(H*self.Y_MIN_RATIO)),
                      (int(W*self.X_MAX_START_RATIO),
                       int(H*self.Y_MAX_START_RATIO)),
                      (0, 0, 255), 1)

        def get_b_center(bbox, H=H, W=W):
            return int(H*(bbox.xmax+bbox.xmin) / 2), int(W*bbox.ymax)

        def draw_boxes(image, boxes, LABELS=None, COLOR=(0, 255, 0), BOX_THICKNESS=1):
            image_h, image_w, _ = image.shape
            for box in boxes:
                xmin = int(box.xmin*image_w)
                ymin = int(box.ymin*image_h)
                xmax = int(box.xmax*image_w)
                ymax = int(box.ymax*image_h)

                cv2.rectangle(image, (xmin, ymin),
                              (xmax, ymax), COLOR, BOX_THICKNESS)
                if LABELS is not None:
                    cv2.putText(image,
                                LABELS[box.get_label()] + ' ' +
                                '{:.2f}'.format(box.get_score()),
                                (xmin, ymin - 13),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1e-3 * image_h,
                                (0, 255, 0), 1)

        for track_set in self.tracks_archive:
            for i in range(len(track_set)):
                if i != len(track_set)-1:
                    c1 = get_b_center(track_set[i])
                    c2 = get_b_center(track_set[i+1])
                    cv2.line(frame, c1, c2, (0, 255, 255), 2)

        draw_boxes(frame, bboxes, LABELS=LABELS)
        # draw_boxes(frame, self.last_boxes, COLOR=(0, 0, 255))
        # draw_boxes(frame, self.moved_last_boxes, COLOR=(0, 0, 0))
        draw_boxes(frame, self.leaving_boxes,
                   COLOR=(255, 0, 0), BOX_THICKNESS=4)
        # self.last_boxes = []
        # self.moved_last_boxes = []
        self.leaving_boxes = []
        self.bboxes_new = []

    # def draw_debug(self, frame, LABELS=None):
    #     # draw horz
    #     for track in self.tracks_list:
    #         track.xmin = track.xmin_upd - track.delta_x
    #         track.ymin = track.ymin_upd - track.delta_y
    #         track.xmax = track.xmax_upd - track.delta_x
    #         track.ymax = track.ymax_upd - track.delta_y
    #     # end box
    #     cv2.rectangle(frame,
    #                   (0, int(self.Y_MIN_RATIO*self.H)),
    #                   (int(self.X_MAX_END_RATIO*self.W),
    #                    int(self.Y_MAX_END_RATIO*self.H)),
    #                   (0, 0, 255), 1)
    #     # start box
    #     cv2.rectangle(frame,
    #                   (0, int(self.Y_MIN_RATIO*self.H)),
    #                   (int(self.X_MAX_START_RATIO*self.W),
    #                    int(self.Y_MAX_START_RATIO*self.W)),
    #                   (0, 0, 255), 1)

    #     def get_b_center(bbox, H=self.H, W=self.W):
    #         return int(H*(bbox.xmax+bbox.xmin) / 2), int(W*bbox.ymax)

    #     def draw_boxes(image, boxes, LABELS=None, COLOR=(0, 255, 0), BOX_THICKNESS=1):
    #         image_h, image_w, _ = image.shape
    #         for box in boxes:
    #             xmin = int(box.xmin*image_w)
    #             ymin = int(box.ymin*image_h)
    #             xmax = int(box.xmax*image_w)
    #             ymax = int(box.ymax*image_h)

    #             cv2.rectangle(image, (xmin, ymin),
    #                           (xmax, ymax), COLOR, BOX_THICKNESS)
    #             if LABELS is not None:
    #                 cv2.putText(image,
    #                             LABELS[box.label] + ' ' +
    #                             '{:.2f}'.format(box.score),
    #                             (xmin, ymin - 13),
    #                             cv2.FONT_HERSHEY_SIMPLEX,
    #                             1e-3 * image_h,
    #                             (0, 255, 0), 1)

    #     for track_new in self.tracks_list:
    #         is_new = True
    #         for full_track in self.full_tracks:
    #             if full_track.id == track_new.id:
    #                 is_new = False
    #                 full_track.centers += [get_b_center(track_new)]

    #                 c_last = None
    #                 for c in full_track.centers:
    #                     if c_last is not None:
    #                         print("Connecting: ", c_last, c)
    #                         cv2.line(frame, c_last, c, (0, 255, 255), 2)
    #                     c_last = c
    #                 break
    #         if is_new:
    #             self.full_tracks += [Full_Track(id_=track_new.id,
    #                                             c=get_b_center(track_new))]

    #         if track_new.counted:
    #             self.leaving_tracks += [track_new]

    #     draw_boxes(frame, self.tracks_list, LABELS=LABELS)
    #     # draw_boxes(frame, self.last_boxes, COLOR=(0, 0, 255))
    #     # draw_boxes(frame, self.moved_last_boxes, COLOR=(0, 0, 0))
    #     draw_boxes(frame, self.leaving_tracks,
    #                COLOR=(255, 0, 0), BOX_THICKNESS=4)
    #     self.last_boxes = []
    #     self.moved_last_boxes = []
    #     self.leaving_tracks = []

    #     print("Full track centers: ", full_track.centers)


def test_static():
    if compile:
        os.system("gcc -c tracker.c && gcc -shared -o tracker.so tracker.o")
    libc = ctypes.CDLL("./tracker.so")
    num_limit = 10000
    fn_name = "test_static"
    for i in range(10):
        in_data = np.array([i], dtype=np.float32)
        out_data = np.zeros(num_limit, dtype=np.float32)
        out_len = np.zeros(1, dtype=np.float32)

        getattr(libc, fn_name)(ctypes.c_int(len(in_data)),
                               ctypes.c_void_p(in_data.ctypes.data),
                               ctypes.c_void_p(out_len.ctypes.data),
                               ctypes.c_void_p(out_data.ctypes.data))
        out_data = out_data[:int(out_len)]
        print(int(out_data))


void bbox_linked_list_to_array()
{
    //* FORMAT: float[6]
    //* [xmin, ymin, xmax, ymax, label, score]

    arr_bbox.num = get_num_bbox();
    arr_bbox.data = (float *)malloc(arr_bbox.num * sizeof(float) * NUM_FLOATS_IN_BBOX_ELEMENT);

    int i = 0;
    struct BoundBox *p = bbox;
    while (p)
    {
        arr_bbox.data[i] = p->xmin;
        i++;
        arr_bbox.data[i] = p->ymin;
        i++;
        arr_bbox.data[i] = p->xmax;
        i++;
        arr_bbox.data[i] = p->ymax;
        i++;
        arr_bbox.data[i] = p->label;
        i++;
        arr_bbox.data[i] = p->score;
        i++;

        p = p->next;
    }
}
void track_array_to_linked_list()
{
    int i = 0;
    struct Track *t;
    for (int k = 0; k < arr_track.num; k++)
    {
        t = (struct Track *)malloc(sizeof(struct Track));
        t->id = (int)arr_track.data[i];
        i++;
        t->delta_x = arr_track.data[i];
        i++;
        t->delta_y = arr_track.data[i];
        i++;
        t->miss = (int)arr_track.data[i];
        i++;

        t->label = (char)arr_track.data[i];
        i++;
        t->score = arr_track.data[i];
        i++;
        t->counted = (char)arr_track.data[i];
        i++;
        t->num_frames = (int)arr_track.data[i];
        i++;

        t->xmin_upd = arr_track.data[i];
        i++;
        t->ymin_upd = arr_track.data[i];
        i++;
        t->xmax_upd = arr_track.data[i];
        i++;
        t->ymax_upd = arr_track.data[i];
        i++;

        // t->sum_scores = {0.0};
        add_track(t);
    }
}
