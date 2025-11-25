# src/zoning.py
import numpy as np
import supervision as sv
from .config import REL_POLYGON
import supervision as sv

def _polygon_from_shape(h, w):
    pts = []
    for x_rel, y_rel in REL_POLYGON:
        x = int(x_rel * w)
        y = int(y_rel * h)
        pts.append([x, y])
    return np.array(pts, dtype=int)

def build_zone_and_annotators_for_frame(frame_shape):
    h, w = frame_shape[:2]
    polygon = _polygon_from_shape(h, w)

    zone = sv.PolygonZone(polygon=polygon)
    
    box_annot   = sv.BoundingBoxAnnotator(thickness=2)
    label_annot = sv.LabelAnnotator(text_thickness=2, text_scale=0.6)
    zone_annot  = sv.PolygonZoneAnnotator(
        zone=zone, color=sv.Color.WHITE, thickness=2, text_thickness=2, text_scale=0.8
    )
    return zone, box_annot, label_annot, zone_annot
