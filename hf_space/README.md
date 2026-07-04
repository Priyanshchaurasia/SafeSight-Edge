---
title: SafeSight Edge
emoji: 🦺
colorFrom: yellow
colorTo: red
sdk: gradio
sdk_version: 5.9.1
app_file: app.py
pinned: false
license: mit
short_description: Blind-spot person detection + PPE violations for heavy machinery
---

# SafeSight Edge — Blind-Spot Guardian for Heavy Machinery

Real-time person detection with danger-zone intrusion logic (yellow = warn,
red = stop) and PPE violation detection (missing hardhat / safety vest),
using a YOLOv8n model fine-tuned on 10 construction-safety classes.

Struck-by incidents are among the leading causes of death in construction
and mining. SafeSight Edge gives heavy machines their own eyes: cameras +
on-device AI that distinguishes a human in the machine's blind spot and
reacts locally in under 100 ms — no cloud, no connectivity required.

**Note:** this Space is a *cloud demo for accessibility*. The production
system is edge AI — it runs fully on-machine (Jetson-class hardware) with
an offline-first architecture; incidents sync opportunistically to a site
dashboard for near-miss analytics.

Built for **Tata Technologies InnoVent-27** (AI at the Edge — Industrial
Heavy Machinery: Operator Safety & Human–Machine Interaction) by
**Priyansh Chaurasia — Team Unixerse**.

## How it works
1. YOLOv8n (fine-tuned) detects Person + PPE classes per frame
2. Each person's ground-contact point is tested against configurable
   yellow/red danger-zone polygons (point-in-polygon)
3. Yellow entry → warning; red entry → alarm + machine stop signal
4. NO-Hardhat / NO-Safety Vest detections are flagged as PPE violations
