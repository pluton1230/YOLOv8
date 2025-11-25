from flask import Flask, Response, jsonify, send_from_directory, request
from flask_cors import CORS
import threading, time, cv2

from src.zoning import build_zone_and_annotators_for_frame
from src.detector import PeopleCounter
from src.config import AREA_M2, MAX_AFORO

app = Flask(__name__)
CORS(app)

state_lock = threading.Lock()
last_jpg = None
last_count = 0

# Componentes del pipeline
zone = box_annot = label_annot = zone_annot = None
counter = PeopleCounter()

class SourceReader(threading.Thread):
    def __init__(self, src):
        super().__init__(daemon=True)
        self.src = src
        self.cap = None
        self.running = True

    def open_cap(self):
        # Elegir backend según el tipo de fuente
        backend = cv2.CAP_FFMPEG if isinstance(self.src, str) else 0
        self.cap = cv2.VideoCapture(self.src, backend)
        # minimizar buffering si es RTSP/MJPEG
        try:
            self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        except Exception:
            pass

    def run(self):
        global last_jpg, last_count, zone, box_annot, label_annot, zone_annot

        self.open_cap()
        while self.running:
            ok, frame = (self.cap.read() if self.cap is not None else (False, None))
            if not ok or frame is None:
                # reconectar cada 1s si se corta
                time.sleep(1.0)
                if self.cap is not None:
                    try: self.cap.release()
                    except: pass
                self.open_cap()
                continue

            # (Re)construir zona si cambia el tamaño
            if zone is None or getattr(zone, "_shape", None) != frame.shape[:2]:
                zone, box_annot, label_annot, zone_annot = build_zone_and_annotators_for_frame(frame.shape)
                zone._shape = frame.shape[:2]

            # Inferir, anotar, contar
            annotated, people = counter.infer_and_count(frame, zone, box_annot, label_annot, zone_annot)
            ok_jpg, jpg = cv2.imencode(".jpg", annotated, [int(cv2.IMWRITE_JPEG_QUALITY), 70])
            if ok_jpg:
                with state_lock:
                    last_jpg = jpg.tobytes()
                    last_count = int(people)

            # baja un poco la carga en CPU si no hay GPU
            time.sleep(0.01)

    def stop(self):
        self.running = False
        try:
            if self.cap is not None:
                self.cap.release()
        except:
            pass

readers = {}
def get_reader(key, src):
    r = readers.get(key)
    if r is None or not r.is_alive():
        r = SourceReader(src)
        r.start()
        readers[key] = r
    return r

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/video")
def video():
    def gen():
        while True:
            with state_lock:
                frame = last_jpg
            if frame is not None:
                yield b"--frame\r\nContent-Type: image/jpeg\r\n\r\n" + frame + b"\r\n"
            time.sleep(0.03)  # ~33fps máx envío
    return Response(gen(), mimetype="multipart/x-mixed-replace; boundary=frame")

@app.route("/count")
def count():
    with state_lock:
        c = last_count

    density = c / AREA_M2 if AREA_M2 > 0 else 0.0
    over = c > MAX_AFORO

    return jsonify({
        "people": c,
        "area_m2": AREA_M2,
        "density": density,
        "max_aforo": MAX_AFORO,
        "over_capacity": over,
        "fine": over
    })


@app.route("/source", methods=["POST"])
def change_source():
    data = request.get_json(silent=True) or {}
    src_raw = str(data.get("src", "0")).strip()

    for r in readers.values():
        try:
            r.stop()
        except:
            pass
    readers.clear()

    if src_raw.isdigit():
        source = int(src_raw)
    else:
        source = src_raw

    get_reader("active", source)
    return jsonify({"ok": True, "src": src_raw})



if __name__ == "__main__":
    get_reader("active", 0)
    app.run(host="0.0.0.0", port=5000, threaded=True)
