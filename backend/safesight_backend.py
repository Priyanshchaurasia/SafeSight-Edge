"""
SafeSight Edge — on-machine backend (demo, v2)
Team Unixerse (Priyansh Chaurasia) — InnoVent-27

v2 changes:
- Zone logic uses ONLY the 'Person' class (model has 10 classes)
- Bonus: PPE violation detection (NO-Hardhat / NO-Safety Vest -> orange boxes)
- 3-frame debounce so zone events don't spam the log
- Local OpenCV preview window (works even without the browser frontend)

Run:  python safesight_backend.py     (press Q in the preview window to quit)
Deps: pip install ultralytics opencv-python websockets
"""

import asyncio, base64, csv, json, os, time
from datetime import datetime

import cv2
import numpy as np
import websockets
from ultralytics import YOLO

# ---------------- config ----------------
MODEL_PATH = "best.pt"
CAM_INDEX = 0
CONF = 0.40
JPEG_QUALITY = 70
PORT = 8765
SNAP_DIR = "snapshots"
LOG_FILE = "events.csv"
SHOW_LOCAL_WINDOW = True     # OpenCV preview — record this if the browser fails
DEBOUNCE_FRAMES = 3          # state must persist this many frames to count

YELLOW_ZONE = [(0.14, 1.00), (0.30, 0.42), (0.72, 0.42), (0.90, 1.00)]
RED_ZONE    = [(0.28, 1.00), (0.38, 0.62), (0.64, 0.62), (0.76, 1.00)]

PPE_VIOLATION_CLASSES = {"NO-Hardhat", "NO-Safety Vest"}
# -----------------------------------------

os.makedirs(SNAP_DIR, exist_ok=True)
if not os.path.exists(LOG_FILE):
    with open(LOG_FILE, "w", newline="") as f:
        csv.writer(f).writerow(["timestamp", "event", "persons", "ppe_violations", "snapshot"])

model = YOLO(MODEL_PATH)
print(f"[SafeSight] model loaded: {MODEL_PATH}")
print(f"[SafeSight] classes: {model.names}")
PERSON_ID = next(k for k, v in model.names.items() if v.lower() == "person")
print(f"[SafeSight] zone logic uses class id {PERSON_ID} ('Person') only")

clients = set()

COL_RED = (40, 55, 220)
COL_YELLOW = (30, 190, 245)
COL_GREEN = (90, 200, 90)
COL_ORANGE = (0, 140, 255)


def px_poly(poly, w, h):
    return np.array([(int(x * w), int(y * h)) for x, y in poly], np.int32)


def zone_of(point, red_poly, yellow_poly):
    if cv2.pointPolygonTest(red_poly, point, False) >= 0:
        return "RED"
    if cv2.pointPolygonTest(yellow_poly, point, False) >= 0:
        return "YELLOW"
    return "CLEAR"


def log_event(event, persons, ppe, frame):
    ts = datetime.now()
    ts_s = ts.strftime("%Y-%m-%d %H:%M:%S")
    snap = ""
    if event == "RED":
        snap = os.path.join(SNAP_DIR, ts.strftime("red_%Y-%m-%d_%H-%M-%S_%f") + ".jpg")
        cv2.imwrite(snap, frame)
    with open(LOG_FILE, "a", newline="") as f:
        csv.writer(f).writerow([ts_s, event, persons, ppe, snap])
    print(f"[SafeSight] {ts_s}  {event}  persons={persons}  ppe_violations={ppe}  {snap}")


async def handler(ws):
    clients.add(ws)
    print(f"[SafeSight] frontend connected ({len(clients)} client(s))")
    try:
        await ws.wait_closed()
    finally:
        clients.discard(ws)
        print("[SafeSight] frontend disconnected")


async def broadcast(payload):
    for ws in list(clients):
        try:
            await ws.send(payload)
        except Exception:
            clients.discard(ws)


async def pipeline():
    cap = cv2.VideoCapture(CAM_INDEX)
    if not cap.isOpened():
        raise RuntimeError("Webcam not found — try CAM_INDEX = 1")
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 960)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 540)

    committed_state = "CLEAR"     # debounced state
    pending_state, pending_count = "CLEAR", 0
    fps_t, fps_n, fps = time.time(), 0, 0.0

    while True:
        ok, frame = cap.read()
        if not ok:
            await asyncio.sleep(0.05)
            continue
        h, w = frame.shape[:2]
        red_poly = px_poly(RED_ZONE, w, h)
        yellow_poly = px_poly(YELLOW_ZONE, w, h)

        t0 = time.time()
        res = model(frame, conf=CONF, verbose=False)[0]
        infer_ms = (time.time() - t0) * 1000

        overlay = frame.copy()
        cv2.fillPoly(overlay, [yellow_poly], COL_YELLOW)
        cv2.fillPoly(overlay, [red_poly], COL_RED)
        frame = cv2.addWeighted(overlay, 0.25, frame, 0.75, 0)
        cv2.polylines(frame, [yellow_poly], True, COL_YELLOW, 3)
        cv2.polylines(frame, [red_poly], True, COL_RED, 3)

        raw_state, persons, ppe = "CLEAR", 0, 0
        order = {"CLEAR": 0, "YELLOW": 1, "RED": 2}

        for box in res.boxes:
            cls_name = model.names[int(box.cls[0])]
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            conf = float(box.conf[0])

            if int(box.cls[0]) == PERSON_ID:
                persons += 1
                foot = ((x1 + x2) // 2, y2)
                z = zone_of(foot, red_poly, yellow_poly)
                if order[z] > order[raw_state]:
                    raw_state = z
                color = COL_RED if z == "RED" else COL_YELLOW if z == "YELLOW" else COL_GREEN
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
                label = f"PERSON {conf:.2f}"
                cv2.rectangle(frame, (x1, y1 - 26), (x1 + 150, y1), color, -1)
                cv2.putText(frame, label, (x1 + 5, y1 - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.circle(frame, foot, 6, color, -1)

            elif cls_name in PPE_VIOLATION_CLASSES:
                ppe += 1
                cv2.rectangle(frame, (x1, y1), (x2, y2), COL_ORANGE, 2)
                label = cls_name.upper()
                cv2.rectangle(frame, (x1, y1 - 22), (x1 + 12 + 11 * len(label), y1), COL_ORANGE, -1)
                cv2.putText(frame, label, (x1 + 5, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

        # ---- debounce ----
        if raw_state == pending_state:
            pending_count += 1
        else:
            pending_state, pending_count = raw_state, 1
        if pending_count >= DEBOUNCE_FRAMES and pending_state != committed_state:
            committed_state = pending_state
            if committed_state in ("RED", "YELLOW"):
                log_event(committed_state, persons, ppe, frame)

        if committed_state == "RED":
            cv2.rectangle(frame, (0, 0), (w, 56), (35, 35, 200), -1)
            cv2.putText(frame, "RED ZONE INTRUSION - MACHINE STOP SIGNAL ISSUED",
                        (20, 38), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 255), 2)
        if ppe > 0:
            cv2.putText(frame, f"PPE VIOLATIONS: {ppe}", (20, h - 20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.75, COL_ORANGE, 2)

        fps_n += 1
        if time.time() - fps_t >= 1.0:
            fps = fps_n / (time.time() - fps_t)
            fps_t, fps_n = time.time(), 0

        if SHOW_LOCAL_WINDOW:
            cv2.imshow("SafeSight Edge — local preview (press Q to quit)", frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break

        ok, jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
        if ok:
            await broadcast(json.dumps({
                "type": "frame",
                "jpg": base64.b64encode(jpg.tobytes()).decode(),
                "state": committed_state,
                "persons": persons,
                "ppe": ppe,
                "infer_ms": round(infer_ms, 1),
                "fps": round(fps, 1),
            }))
        await asyncio.sleep(0.001)

    cap.release()
    cv2.destroyAllWindows()


async def main():
    async with websockets.serve(handler, "0.0.0.0", PORT, max_size=None):
        print(f"[SafeSight] streaming on ws://localhost:{PORT} — open the frontend now")
        await pipeline()


if __name__ == "__main__":
    asyncio.run(main())
