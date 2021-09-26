import numpy as np
class BoundBox:
    def __init__(self, ndarray):

        self.two_points = ndarray[:4].reshape(2,2) #[[xmin,ymin],[xmax,ymax]]
        self.conf = ndarray[4]
        self.conf_classes = ndarray[5:]
        self.label_i = np.argmax(ndarray[5:])

        self.set()

    def set(self):
        self.point = np.average(self.two_points, weights=[[1,1],[1,6]], axis=0)

    @property
    def wh(self):
        return self.two_points[1] - self.two_points[0]

    @staticmethod
    def _interval_overlap(interval_a, interval_b):
        x1, x2 = interval_a
        x3, x4 = interval_b

        if x3 < x1:
            if x4 < x1:
                return 0
            else:
                return min(x2, x4) - x1
        else:
            if x2 < x3:
                return 0
            else:
                return min(x2, x4) - x3

    @staticmethod
    def get_iou(box1, box2):

        intersect_w = BoundBox._interval_overlap(box1.two_points[:,0],box2.two_points[:,0])
        intersect_h = BoundBox._interval_overlap(box1.two_points[:,1],box2.two_points[:,1])

        intersect = intersect_w * intersect_h

        w1, h1 = box1.two_points[1]-box1.two_points[0]
        w2, h2 = box2.two_points[1]-box2.two_points[0]

        union = w1*h1 + w2*h2 - intersect

        return float(intersect) / union

def draw_boxes(image, boxes, labels):
    import cv2
    wh = np.array([image.shape[1],image.shape[0]])
    # print('boxes = ', boxes)
    for box in boxes:
        p1,p2 = (box.two_points * wh[None,:]).astype(np.int32)

        cv2.rectangle(image, tuple(p1), tuple(p2), (0, 255, 0), 3)
        cv2.putText(image,
                    f"{labels[box.label_i]} {box.conf:.2f}",
                    (p1[0], p1[1] - 13),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1e-3 * wh[1],
                    (0, 255, 0), 2)

    return image
