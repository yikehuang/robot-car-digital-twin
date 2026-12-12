"""Original Colab function. The notebook supplies model, cfg, cv2, torch and nms."""
def detect_both_views(image):
    views = []
    for flipped in (False, True):
        frame = cv2.flip(image, 1) if flipped else image
        out = model.predict(frame, imgsz=cfg['imgsz'], conf=cfg['candidate_conf'],
                            iou=cfg['nms_iou'], verbose=False)[0].boxes
        boxes, scores = out.xyxy.cpu().clone(), out.conf.cpu().clone()
        if flipped:
            boxes[:, [0, 2]] = image.shape[1] - boxes[:, [2, 0]]
        views.append((boxes, scores))
    def filter_views(selected):
        boxes = torch.cat([b for b, _ in selected])
        scores = torch.cat([s for _, s in selected])
        keep = nms(boxes, scores, cfg['nms_iou'])
        show = keep[scores[keep] >= 0.25]  # Same raw confidence threshold for both variants.
        return boxes[show], scores[show]

    original_boxes, _ = filter_views(views[:1])
    boxes, scores = filter_views(views)
    return len(original_boxes), boxes, scores

