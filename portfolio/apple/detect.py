"""Single-class Fit220 flip fusion, adapted from the project comparison script."""
import argparse

import cv2
import torch
from torchvision.ops import nms
from ultralytics import YOLO

E = dict(imgsz=768, candidate_conf=0.05, nms_iou=0.35)


def detect_with_flip(model, img, device):
    views = []
    for flipped in (False, True):
        frame = cv2.flip(img, 1) if flipped else img
        b = model.predict(frame, imgsz=E['imgsz'], conf=E['candidate_conf'], iou=E['nms_iou'],
                          device=device, verbose=False)[0].boxes
        boxes, scores = b.xyxy.cpu().clone(), b.conf.cpu().clone()
        if flipped:
            boxes[:, [0, 2]] = img.shape[1] - boxes[:, [2, 0]]
        views.append((boxes, scores))
    boxes = torch.cat([v[0] for v in views])
    scores = torch.cat([v[1] for v in views])
    keep = nms(boxes, scores, E['nms_iou'])
    return boxes[keep].numpy(), scores[keep].numpy()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("weights")
    parser.add_argument("image")
    parser.add_argument("--threshold", type=float, default=0.25)
    args = parser.parse_args()
    image = cv2.imread(args.image)
    if image is None:
        parser.error("Cannot read image")
    if not 0.05 <= args.threshold <= 1:
        parser.error("Threshold must be between 0.05 and 1")
    boxes, scores = detect_with_flip(YOLO(args.weights), image,
                                     0 if torch.cuda.is_available() else "cpu")
    print("Apple count", int((scores >= args.threshold).sum()))
    for box, score in zip(boxes, scores):
        if score >= args.threshold:
            print(box.tolist(), float(score))
