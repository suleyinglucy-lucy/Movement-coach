"""Localhost web demo for the AI Movement Coach."""

from __future__ import annotations

import base64
import csv
import tempfile
import uuid
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from flask import Flask, render_template, request, send_file

from app import choose_side, ensure_model, knee_measurement, shoulder_measurement, sitstand_measurement
from exercise_logic import KneeExtensionCounter, ShoulderRaiseCounter, SitToStandCounter


app = Flask(__name__)
RESULTS = Path("results")
RESULTS.mkdir(exist_ok=True)
LIVE_STATES = {}
LIVE_LANDMARKER = None


def get_live_landmarker():
    global LIVE_LANDMARKER
    if LIVE_LANDMARKER is None:
        options = mp.tasks.vision.PoseLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_path=str(ensure_model())),
            running_mode=mp.tasks.vision.RunningMode.IMAGE,
            min_pose_detection_confidence=0.5,
            min_pose_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        LIVE_LANDMARKER = mp.tasks.vision.PoseLandmarker.create_from_options(options)
    return LIVE_LANDMARKER


def new_counter(exercise):
    if exercise == "knee":
        return KneeExtensionCounter()
    if exercise == "sitstand":
        return SitToStandCounter()
    return ShoulderRaiseCounter()


def analyze_live_frame(encoded_frame, exercise, client_id):
    state = LIVE_STATES.setdefault(client_id, {"exercise": exercise, "counter": new_counter(exercise)})
    if state["exercise"] != exercise:
        state.update({"exercise": exercise, "counter": new_counter(exercise)})
    raw = base64.b64decode(encoded_frame.split(",", 1)[-1])
    frame = cv2.imdecode(np.frombuffer(raw, dtype=np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        return {"ok": False, "message": "Could not read camera frame"}
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = get_live_landmarker().detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    confidence = 0.0
    angle = None
    trunk_lean = None
    counter = state["counter"]
    if result.pose_landmarks:
        landmarks = result.pose_landmarks[0]
        if exercise == "knee":
            angle, confidence, _ = knee_measurement(landmarks, choose_side(landmarks))
            output = counter.update(angle)
        elif exercise == "sitstand":
            body_ratio, confidence = sitstand_measurement(landmarks)
            output = counter.update(body_ratio)
        else:
            angle, trunk_lean, confidence = shoulder_measurement(landmarks)
            output = counter.update(angle, trunk_lean)
    else:
        output = counter.update(None) if exercise != "shoulder" else counter.update(None, None)
    return {"ok": True, "confidence": round(confidence, 2),
            "angle": None if angle is None else round(angle, 1),
            "trunk_lean": None if trunk_lean is None else round(trunk_lean, 2),
            "repetitions": output["repetitions"], "message": output["message"]}


def analyze_video(video_path: str, exercise: str):
    if exercise == "knee":
        counter = KneeExtensionCounter()
    elif exercise == "sitstand":
        counter = SitToStandCounter()
    else:
        counter = ShoulderRaiseCounter()

    cap = cv2.VideoCapture(video_path)
    rows = []
    frame_number = 0
    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(ensure_model())),
        running_mode=mp.tasks.vision.RunningMode.IMAGE,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5,
        min_tracking_confidence=0.5,
    )
    with mp.tasks.vision.PoseLandmarker.create_from_options(options) as pose:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame_number += 1
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            result = pose.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
            confidence = 0.0
            angle = None
            body_ratio = None
            trunk_lean = None

            if result.pose_landmarks:
                landmarks = result.pose_landmarks[0]
                if exercise == "knee":
                    angle, confidence, _ = knee_measurement(landmarks, choose_side(landmarks))
                    state = counter.update(angle, now=frame_number / 30.0)
                elif exercise == "sitstand":
                    body_ratio, confidence = sitstand_measurement(landmarks)
                    state = counter.update(body_ratio, now=frame_number / 30.0)
                else:
                    angle, trunk_lean, confidence = shoulder_measurement(landmarks)
                    state = counter.update(angle, trunk_lean)
            else:
                state = counter.update(None) if exercise != "shoulder" else counter.update(None, None)

            rows.append({
                "frame": frame_number,
                "confidence": round(confidence, 3),
                "angle": "" if angle is None else round(angle, 2),
                "body_ratio": "" if body_ratio is None else round(body_ratio, 3),
                "trunk_lean": "" if trunk_lean is None else round(trunk_lean, 3),
                "repetitions": state["repetitions"],
                "message": state["message"],
            })
    cap.release()
    return rows


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")
    upload = request.files.get("video")
    exercise = request.form.get("exercise", "knee")
    manual = int(request.form.get("manual_reps", "0") or 0)
    if not upload or not upload.filename:
        return render_template("index.html", error="Please choose a video file.")

    suffix = Path(upload.filename).suffix or ".mp4"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp:
        upload.save(temp.name)
        rows = analyze_video(temp.name, exercise)

    detected = rows[-1]["repetitions"] if rows else 0
    csv_name = f"analysis_{uuid.uuid4().hex[:8]}.csv"
    csv_path = RESULTS / csv_name
    with csv_path.open("w", newline="") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=rows[0].keys() if rows else ["frame"])
        writer.writeheader()
        writer.writerows(rows)

    return render_template("result.html", exercise=exercise, detected=detected,
                           manual=manual, difference=detected - manual if manual else None,
                           rows=rows[-20:], csv_name=csv_name)


@app.route("/download/<filename>")
def download(filename):
    return send_file(RESULTS / filename, as_attachment=True)


@app.post("/api/reset")
def reset_live():
    payload = request.json or {}
    client_id = payload.get("client_id", "default")
    exercise = payload.get("exercise", "knee")
    LIVE_STATES[client_id] = {"exercise": exercise, "counter": new_counter(exercise)}
    return {"ok": True}


@app.post("/api/frame")
def live_frame():
    payload = request.json or {}
    return analyze_live_frame(payload.get("frame", ""), payload.get("exercise", "knee"), payload.get("client_id", "default"))


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
