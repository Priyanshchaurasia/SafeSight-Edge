"""
SafeSight Edge — Hugging Face Space demo
Team Unixerse (Priyansh Chaurasia)

Cloud-hosted demo of an edge-AI system: blind-spot person detection with
zone-intrusion logic + PPE violation detection for heavy machinery.
(Production system runs fully on-device; this Space exists so anyone can
try the model from a browser.)
"""

import cv2
import numpy as np
import gradio as gr
from ultralytics import YOLO

MODEL = YOLO("best.pt")
PERSON_ID = next(k for k, v in MODEL.names.items() if v.lower() == "person")
PPE_VIOLATIONS = {"NO-Hardhat", "NO-Safety Vest"}
CONF = 0.40

YELLOW_ZONE = [(0.14, 1.00), (0.30, 0.42), (0.72, 0.42), (0.90, 1.00)]
RED_ZONE    = [(0.28, 1.00), (0.38, 0.62), (0.64, 0.62), (0.76, 1.00)]

COL_RED, COL_YELLOW, COL_GREEN, COL_ORANGE = (220, 55, 40), (245, 190, 30), (90, 200, 90), (255, 140, 0)


def px_poly(poly, w, h):
    return np.array([(int(x * w), int(y * h)) for x, y in poly], np.int32)


def zone_of(pt, red_poly, yellow_poly):
    if cv2.pointPolygonTest(red_poly, pt, False) >= 0:
        return "RED"
    if cv2.pointPolygonTest(yellow_poly, pt, False) >= 0:
        return "YELLOW"
    return "CLEAR"


def process(frame):
    """frame: RGB numpy array from webcam/upload -> annotated RGB frame + status text"""
    if frame is None:
        return None, "No frame"
    h, w = frame.shape[:2]
    red_poly, yellow_poly = px_poly(RED_ZONE, w, h), px_poly(YELLOW_ZONE, w, h)

    res = MODEL(frame, conf=CONF, verbose=False)[0]

    overlay = frame.copy()
    cv2.fillPoly(overlay, [yellow_poly], COL_YELLOW)
    cv2.fillPoly(overlay, [red_poly], COL_RED)
    frame = cv2.addWeighted(overlay, 0.25, frame, 0.75, 0)
    cv2.polylines(frame, [yellow_poly], True, COL_YELLOW, 3)
    cv2.polylines(frame, [red_poly], True, COL_RED, 3)

    state, persons, ppe = "CLEAR", 0, 0
    order = {"CLEAR": 0, "YELLOW": 1, "RED": 2}

    for box in res.boxes:
        name = MODEL.names[int(box.cls[0])]
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        conf = float(box.conf[0])
        if int(box.cls[0]) == PERSON_ID:
            persons += 1
            foot = ((x1 + x2) // 2, y2)
            z = zone_of(foot, red_poly, yellow_poly)
            if order[z] > order[state]:
                state = z
            color = COL_RED if z == "RED" else COL_YELLOW if z == "YELLOW" else COL_GREEN
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 3)
            cv2.rectangle(frame, (x1, y1 - 26), (x1 + 150, y1), color, -1)
            cv2.putText(frame, f"PERSON {conf:.2f}", (x1 + 5, y1 - 7),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            cv2.circle(frame, foot, 6, color, -1)
        elif name in PPE_VIOLATIONS:
            ppe += 1
            cv2.rectangle(frame, (x1, y1), (x2, y2), COL_ORANGE, 2)
            lbl = name.upper()
            cv2.rectangle(frame, (x1, y1 - 22), (x1 + 12 + 11 * len(lbl), y1), COL_ORANGE, -1)
            cv2.putText(frame, lbl, (x1 + 5, y1 - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)

    if state == "RED":
        cv2.rectangle(frame, (0, 0), (w, 52), (200, 35, 30), -1)
        cv2.putText(frame, "RED ZONE INTRUSION - MACHINE STOP SIGNAL ISSUED",
                    (16, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2)

    status = f"Zone: {state}  |  Persons: {persons}  |  PPE violations: {ppe}"
    return frame, status


with gr.Blocks(title="SafeSight Edge", theme=gr.themes.Base()) as demo:
    gr.Markdown(
        """
# 🦺 SafeSight Edge — Blind-Spot Guardian for Heavy Machinery
Real-time person detection with **danger-zone intrusion logic** (yellow = warn, red = stop)
and **PPE violation detection** (missing hardhat / safety vest), built on a YOLOv8n model
fine-tuned on 10 construction-safety classes.

⚠️ *This Space is a cloud demo for accessibility. The actual system is **edge AI** — it runs
fully on-device on the machine (Jetson-class hardware) with <100 ms local response and zero
cloud dependency. Built for Tata Technologies InnoVent-27 by Priyansh Chaurasia (Team Unixerse).*

**Try it:** use the webcam tab and step into the red zone (lower-center of the frame).
"""
    )
    with gr.Tab("📷 Live webcam"):
        with gr.Row():
            cam_in = gr.Image(sources=["webcam"], streaming=True, label="Your camera")
            cam_out = gr.Image(label="SafeSight Edge output")
        cam_status = gr.Textbox(label="System status", interactive=False)
        cam_in.stream(process, inputs=cam_in, outputs=[cam_out, cam_status])
    with gr.Tab("🖼️ Upload an image"):
        with gr.Row():
            img_in = gr.Image(label="Construction-site photo")
            img_out = gr.Image(label="SafeSight Edge output")
        img_status = gr.Textbox(label="System status", interactive=False)
        gr.Button("Analyze", variant="primary").click(process, inputs=img_in, outputs=[img_out, img_status])
    gr.Markdown("Model + code: fine-tuned YOLOv8n • zone logic via point-in-polygon on the person's ground-contact point.")

demo.launch()
