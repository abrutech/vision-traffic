import numpy as np
import cv2
import torch
import time
import torchvision

class BoundBox:
    def __init__(self, tensor):

        self.two_points = tensor[:4].cpu().numpy().reshape(2,2) #[[xmin,ymin],[xmax,ymax]]
        self.conf = float(tensor[4])
        self.conf_classes = tensor[5:].cpu().numpy()
        self.label_i = int(torch.argmax(tensor[5:]))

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

def xywh2xyxy(x):
    # Convert nx4 boxes from [x, y, w, h] to [x1, y1, x2, y2] where xy1=top-left, xy2=bottom-right
    y = x.clone() if isinstance(x, torch.Tensor) else np.copy(x)
    y[:, 0] = x[:, 0] - x[:, 2] / 2  # top left x
    y[:, 1] = x[:, 1] - x[:, 3] / 2  # top left y
    y[:, 2] = x[:, 0] + x[:, 2] / 2  # bottom right x
    y[:, 3] = x[:, 1] + x[:, 3] / 2  # bottom right y
    return y

def non_max_suppression(prediction, conf_thres=0.25, iou_thres=0.45, classes=None, agnostic=False, multi_label=False,
                        labels=(), dtype=torch.float):
    """Runs Non-Maximum Suppression (NMS) on inference results

    Returns:
         list of detections, on (n,6) tensor per image [xyxy, conf, cls]
    """

    nc = prediction.shape[2] - 5  # number of classes
    xc = prediction[..., 4] > conf_thres  # candidates

    # Settings
    min_wh, max_wh = 2, 4096  # (pixels) minimum and maximum box width and height
    max_nms = 30000  # maximum number of boxes into torchvision.ops.nms()
    time_limit = 10.0  # seconds to quit after
    redundant = True  # require redundant detections
    multi_label &= nc > 1  # multiple labels per box (adds 0.5ms/img)

    t = time.time()
    output = [torch.empty((0, 5+nc), device=prediction.device)] * prediction.shape[0]
    for xi, x in enumerate(prediction):  # image index, image inference
        # Apply constraints
        # x[((x[..., 2:4] < min_wh) | (x[..., 2:4] > max_wh)).any(1), 4] = 0  # width-height
        x = x[xc[xi]]  # confidence

        # Cat apriori labels if autolabelling
        if labels and len(labels[xi]):
            l = labels[xi]
            v = torch.zeros((len(l), nc + 5), device=x.device)
            v[:, :4] = l[:, 1:5]  # box
            v[:, 4] = 1.0  # conf
            v[range(len(l)), l[:, 0].long() + 5] = 1.0  # cls
            x = torch.cat((x, v), 0)

        # If none remain process next image
        if not x.shape[0]:
            continue

        # Compute conf
        x[:, 5:] *= x[:, 4:5]  # conf = obj_conf * cls_conf

        # Box (center x, center y, width, height) to (x1, y1, x2, y2)
        box = xywh2xyxy(x[:, :4])

        # Detections matrix nx6 (xyxy, conf, cls)
        if multi_label:
            i, j = (x[:, 5:] > conf_thres).nonzero(as_tuple=False).T
            x = torch.cat((box[i], x[i, 4:]), 1)

        # replace conf with class conf
        x[:,4] = x[:,5:].max(1)[0]


        # Check shape
        n = x.shape[0]  # number of boxes
        if not n:  # no boxes
            continue
        elif n > max_nms:  # excess boxes
            x = x[x[:, 4].argsort(descending=True)[:max_nms]]  # sort by confidence

        # Batched NMS
        c = x[:, 5:6] * (0 if agnostic else max_wh)  # classes
        boxes, scores = x[:, :4] + c, x[:, 4]  # boxes (offset by class), scores
        i = torchvision.ops.nms(boxes, scores, iou_thres)  # NMS


        output += [x[i]]
        if (time.time() - t) > time_limit:
            print(f'WARNING: NMS time limit {time_limit}s exceeded')
            break  # time limit exceeded

    return torch.cat(output)