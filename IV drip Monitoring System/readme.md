# 💧 IV Drip Monitor

A computer vision based system for monitoring IV drip flow from video.

The idea is simple: instead of manually watching an IV drip chamber and counting every drop, this project uses a trained YOLO model to detect the drops automatically and estimate the drip rate.

The system also classifies the flow as Slow, Normal, Fast, or No Flow and checks for unusual changes in the dripping pattern.

---

## 🎯 Why I Built This

I wanted to build a computer vision project that goes beyond just detecting an object.

An IV drip chamber is a good example because the drops are small, repeated objects that can be detected from video.

So I built this project by combining:

- Object Detection
- Video Processing
- Drop Counting
- Drip Rate Calculation
- Flow Classification
- Anomaly Detection
- FastAPI
- Streamlit

The goal was to take a trained YOLO model and turn it into a complete working application.

---

## ⚙️ How It Works

The system takes a video of an IV drip chamber as input.

```text
Input Video
     │
     ▼
YOLO Drop Detection
     │
     ▼
Drop Counting
     │
     ▼
Drip Rate Calculation
     │
     ├───────────────┐
     ▼               ▼
Flow Classification  Anomaly Detection
     │               │
     └───────┬───────┘
             ▼
        FastAPI Backend
             │
             ▼
      Streamlit Dashboard