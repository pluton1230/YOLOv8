# src/detector.py
from ultralytics import YOLO
import supervision as sv
from .config import MODEL_PATH, IMG_SIZE, CONF_THRES, IOU_THRES

class PeopleCounter:
    def __init__(self):
        self.model = YOLO(MODEL_PATH)
        try:
            self.model.fuse()
        except Exception:
            pass

    def infer_and_count(self, frame, zone, box_annot, label_annot, zone_annot):
        res = self.model(
            frame, imgsz=IMG_SIZE, conf=CONF_THRES, iou=IOU_THRES, verbose=False
        )[0]

        det = sv.Detections.from_ultralytics(res)
        det = det[det.class_id == 0]  # solo personas

        mask = zone.trigger(detections=det)
        det_in_zone = det[mask]
        people = len(det_in_zone)

        labels = [f"person {c:0.2f}" for c in det.confidence]
        frame = box_annot.annotate(scene=frame, detections=det)
        frame = label_annot.annotate(scene=frame, detections=det, labels=labels)
        frame = zone_annot.annotate(scene=frame)

        return frame, people
