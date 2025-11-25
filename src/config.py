# Modelo YOLO
MODEL_PATH = "yolov8n.pt"

# Tamaño de entrada del modelo
IMG_SIZE = 640

# Umbrales de detección
CONF_THRES = 0.45
IOU_THRES  = 0.50

# Zona RELATIVA (puede cambiar si desea) (0..1) (cuadro blanco)
REL_POLYGON = [
    [0.10, 0.60],  # arriba-izquierda de la zona
    [0.5, 0.60],  # arriba-derecha de la zona
    [0.5, 1.00],  # abajo-derecha de la zona
    [0.0, 1.00]   # abajo-izquierda de la zona
]

# Área (en m²) que representa la zona vigilada por la cámara
AREA_M2 = 3.0

# Máximo de personas permitidas (aforo)
MAX_AFORO = 3