# 🦺 SafeSight Edge

**Real-time blind-spot guardian for heavy machinery — on-device AI that detects people in danger zones and reacts instantly, with zero cloud dependency.**

Built for **Tata Technologies InnoVent-27** (AI at the Edge — Industrial Heavy Machinery: Operator Safety & Human–Machine Interaction) by **Priyansh Chaurasia (Team Unixerse)**.

---

## The problem

"Struck-by" incidents — workers hit by moving machinery — are among the leading causes of death in construction and mining worldwide. Large excavators and dump trucks have blind zones extending several meters that can completely hide a standing adult. Existing fixes fall short: cameras add screens operators ignore, radar/ultrasonic sensors can't tell a person from a wall (so alarms get tuned out), and cloud AI fails exactly where danger lives — remote sites with poor or no connectivity, where a 2–3 second round trip arrives after the accident.

## The solution

SafeSight Edge gives the machine its own eyes and judgment, running entirely on-device:

- **Fine-tuned YOLOv8n** on 10 construction-safety classes: Person, Hardhat, NO-Hardhat, Safety Vest, NO-Safety Vest, Mask, NO-Mask, Safety Cone, machinery, vehicle
- **Zone-intrusion logic**: each detected person's ground-contact point is tested against configurable yellow (warn) / red (stop) polygons via point-in-polygon geometry
- **Tiered alerts**: warning tone on yellow-zone entry; continuous alarm + "machine stop signal" on red-zone intrusion
- **PPE violation detection** in the same inference pass — missing hardhats and hi-vis vests flagged at zero extra compute cost
- **Debounced alerting**: zone state must persist across consecutive frames — no flicker-induced false alarms
- **Tamper-evident local logging**: every incident logged to CSV with a snapshot photo, fully offline
- **Offline-first**: pull the network cable and nothing changes; sync to a site dashboard is opportunistic, never a dependency

```
Cameras on machine ──► Edge AI unit ──► Operator alert (tone/alarm)
                       (YOLOv8n +   ──► Machine stop signal
                        zone logic)  ┈┈► Site dashboard (syncs when online)
```

## Repository structure

```
backend/    Python edge pipeline — YOLO inference, zone logic, alerts, event logging
frontend/   React (Vite) operator view — live annotated stream + system status
hf_space/   Gradio demo for Hugging Face Spaces (cloud demo of the edge system)
assets/     UI mockups and screenshots
```

## Quick start

**Backend** (Python 3.9+):
```bash
cd backend
pip install -r requirements.txt
python safesight_backend.py        # local preview window opens; Q to quit
```

**Frontend** (Node 18+), in a second terminal:
```bash
cd frontend
npm install
npm run dev                        # open the printed URL, click once for audio
```

Walk into the yellow zone → warning tone. Step into the red zone → continuous alarm + MACHINE STOP banner. Check `backend/events.csv` and `backend/snapshots/` for the incident log.

Zone polygons are normalized coordinates at the top of `safesight_backend.py` — tune them to your camera view.

## Tech stack

Python · Ultralytics YOLOv8 (PyTorch) · OpenCV · asyncio · websockets · React + Vite · Web Audio API · Gradio (HF demo)

**Production roadmap:** NVIDIA Jetson deployment with TensorRT INT8 quantization (TFLite for Pi-class), GPIO hard-wired buzzer, CAN bus integration for automated slow/stop, MQTT sync to a FastAPI site dashboard with near-miss heatmaps.

## Why edge?

At a typical reversing speed of 5 km/h a machine covers ~1.4 m/s. An on-machine alert fires before it moves half a meter; a 3-second cloud round trip means 4+ meters of travel — often the entire distance to the victim. The intelligence must live where the danger lives.

## Roadmap

- [x] Fine-tuned 10-class detection model
- [x] Real-time zone-intrusion pipeline with tiered alarms
- [x] PPE violation detection
- [x] Local event logging with snapshots
- [x] React operator view
- [ ] TensorRT INT8 export + Jetson benchmark
- [ ] MQTT sync + site dashboard with near-miss heatmap
- [ ] IR/low-light camera support
- [ ] CAN bus machine-control integration

## License

MIT — see [LICENSE](LICENSE).

## Author

**Priyansh Chaurasia** — Team Unixerse — Tata Technologies InnoVent-27
