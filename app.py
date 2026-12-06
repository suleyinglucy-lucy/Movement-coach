"""Local webcam/video demo for the AI Movement Coach prototype.

Examples:
    python app.py --exercise knee
    python app.py --exercise sitstand --video data/final/sit_to_stand.mp4
"""

from __future__ import annotations

import argparse
import csv
import time
from datetime import datetime
from pathlib import Path
from urllib.request import urlretrieve

import cv2
import mediapipe as mp
import numpy as np

from exercise_logic import KneeExtensionCounter, ShoulderRaiseCounter, SitToStandCounter
from pose_utils import average_visibility, calculate_angle, normalized_midpoint_y, midpoint


LANDMARK = type("Landmark", (), {
    "LEFT_SHOULDER": 11,
    "RIGHT_SHOULDER": 12,
    "LEFT_HIP": 23,
    "RIGHT_HIP": 24,
    "LEFT_KNEE": 25,
    "RIGHT_KNEE": 26,
    "LEFT_ANKLE": 27,
    "RIGHT_ANKLE": 28,
    "LEFT_ELBOW": 13,
    "RIGHT_ELBOW": 14,
    "LEFT_WRIST": 15,
    "RIGHT_WRIST": 16,
})

MODEL_URL = "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task"
MODEL_PATH = Path("models/pose_landmarker_lite.task")


def ensure_model():
    """Download the official lightweight model once."""
    if not MODEL_PATH.exists():
        MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
        print("Downloading the MediaPipe pose model (one-time setup)...")
        urlretrieve(MODEL_URL, MODEL_PATH)
    return MODEL_PATH


def choose_side(landmarks):
    left = average_visibility(landmarks, [LANDMARK.LEFT_HIP, LANDMARK.LEFT_KNEE, LANDMARK.LEFT_ANKLE])
    right = average_visibility(landmarks, [LANDMARK.RIGHT_HIP, LANDMARK.RIGHT_KNEE, LANDMARK.RIGHT_ANKLE])
    return "left" if left >= right else "right"


def knee_measurement(landmarks, side):
    if side == "left":
        ids = (LANDMARK.LEFT_HIP, LANDMARK.LEFT_KNEE, LANDMARK.LEFT_ANKLE)
    else:
        ids = (LANDMARK.RIGHT_HIP, LANDMARK.RIGHT_KNEE, LANDMARK.RIGHT_ANKLE)
    confidence = average_visibility(landmarks, ids)
    if confidence < 0.5:
        return None, confidence, None
    points = [(landmarks[i].x, landmarks[i].y) for i in ids]
    return calculate_angle(points[0], points[1], points[2]), confidence, ids


def sitstand_measurement(landmarks):
    ids = [LANDMARK.LEFT_HIP, LANDMARK.RIGHT_HIP, LANDMARK.LEFT_SHOULDER, LANDMARK.RIGHT_SHOULDER]
    confidence = average_visibility(landmarks, ids)
    if confidence < 0.5:
        return None, confidence
    # In image coordinates, a larger y-coordinate means that the hips are lower.
    # This intentionally uses a simple normalized screen position for the MVP.
    # A production system should calibrate this against the person's standing pose.
    hip_y = normalized_midpoint_y(landmarks, LANDMARK.LEFT_HIP, LANDMARK.RIGHT_HIP)
    return hip_y, confidence


def shoulder_measurement(landmarks):
    left_ids = (LANDMARK.LEFT_SHOULDER, LANDMARK.LEFT_ELBOW, LANDMARK.LEFT_WRIST)
    right_ids = (LANDMARK.RIGHT_SHOULDER, LANDMARK.RIGHT_ELBOW, LANDMARK.RIGHT_WRIST)
    candidates = []
    for ids in (left_ids, right_ids):
        confidence = average_visibility(landmarks, ids)
        if confidence < 0.5:
            continue
        shoulder = (landmarks[ids[0]].x, landmarks[ids[0]].y)
        wrist = (landmarks[ids[2]].x, landmarks[ids[2]].y)
        angle = calculate_angle((shoulder[0], shoulder[1] + 1.0), shoulder, wrist)
        candidates.append((angle, confidence))
    if not candidates:
        return None, None, 0.0
    # For bilateral raises, use the more elevated reliable arm. This prevents
    # a visibility change between left and right from creating angle jumps.
    angle, confidence = max(candidates, key=lambda item: item[0])
    shoulder_x = (landmarks[LANDMARK.LEFT_SHOULDER].x + landmarks[LANDMARK.RIGHT_SHOULDER].x) / 2
    hip_x = (landmarks[LANDMARK.LEFT_HIP].x + landmarks[LANDMARK.RIGHT_HIP].x) / 2
    torso_height = abs((landmarks[LANDMARK.LEFT_SHOULDER].y + landmarks[LANDMARK.RIGHT_SHOULDER].y) / 2 -
                       (landmarks[LANDMARK.LEFT_HIP].y + landmarks[LANDMARK.RIGHT_HIP].y) / 2)
    trunk_lean = abs(shoulder_x - hip_x) / max(torso_height, 0.05)
    return angle, trunk_lean, confidence


def put_text(frame, text, x, y, color=(255, 255, 255), scale=0.7):
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(frame, text, (x, y), cv2.FONT_HERSHEY_SIMPLEX, scale, color, 2, cv2.LINE_AA)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exercise", choices=["knee", "sitstand", "shoulder"], default="knee")
    parser.add_argument("--video", help="Path to a video; omit to use the default webcam")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--log", default="results/session_log.csv")
    args = parser.parse_args()

    Path(args.log).parent.mkdir(parents=True, exist_ok=True)
    source = args.video if args.video else args.camera
    # macOS cameras are most reliable through the AVFoundation backend.
    # Fall back to OpenCV's default backend for non-macOS systems.
    if args.video:
        cap = cv2.VideoCapture(source)
    else:
        cap = cv2.VideoCapture(source, cv2.CAP_AVFOUNDATION)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        raise SystemExit(
            f"Could not open video source: {source}. "
            "On macOS, restart Terminal after granting Camera permission, "
            "then try --camera 0 or --camera 1."
        )

    if args.exercise == "knee":
        counter = KneeExtensionCounter()
    elif args.exercise == "sitstand":
        counter = SitToStandCounter()
    else:
        counter = ShoulderRaiseCounter()
    session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path = Path(args.log)
    new_file = not log_path.exists()
    log_file = log_path.open("a", newline="")
    writer = csv.writer(log_file)
    if new_file:
        writer.writerow(["session", "timestamp", "exercise", "confidence", "angle", "body_ratio", "repetitions", "hold_seconds", "message"])

    model_path = ensure_model()
    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(model_path)),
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
            frame = cv2.flip(frame, 1) if not args.video else frame

            # Some macOS camera backends can return an all-black frame when a
            # Continuity Camera/iPhone source is selected but unavailable to OpenCV.
            # Make that failure visible instead of presenting it as a tracking result.
            if frame is None or frame.size == 0 or float(frame.mean()) < 1.0:
                if frame is None or frame.size == 0:
                    frame = 255 * np.ones((480, 800, 3), dtype="uint8")
                frame[:] = (25, 25, 25)
                put_text(frame, "Camera feed unavailable", 30, 90, (0, 165, 255), 1.0)
                put_text(frame, "Select MacBook Camera in Control Center", 30, 140, (255, 255, 255), 0.7)
                put_text(frame, "or run with --video path/to/video.mp4", 30, 180, (255, 255, 255), 0.7)
                put_text(frame, "Press Q to quit", 30, 230, (200, 200, 200), 0.6)
                cv2.imshow("AI Movement Coach", frame)
                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break
                continue

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
            result = pose.detect(image)
            confidence = 0.0
            angle = None
            body_ratio = None
            trunk_lean = None
            ids = None

            if result.pose_landmarks:
                landmarks = result.pose_landmarks[0]
                if args.exercise == "knee":
                    side = choose_side(landmarks)
                    angle, confidence, ids = knee_measurement(landmarks, side)
                    state = counter.update(angle)
                elif args.exercise == "sitstand":
                    body_ratio, confidence = sitstand_measurement(landmarks)
                    state = counter.update(body_ratio)
                else:
                    angle, trunk_lean, confidence = shoulder_measurement(landmarks)
                    state = counter.update(angle, trunk_lean)
                for landmark in landmarks:
                    x = int(landmark.x * frame.shape[1])
                    y = int(landmark.y * frame.shape[0])
                    cv2.circle(frame, (x, y), 3, (0, 255, 0), -1)
            else:
                state = counter.update(None)

            low_confidence = confidence < 0.5
            status_color = (0, 165, 255) if low_confidence else (0, 220, 0)
            put_text(frame, f"Exercise: {args.exercise}", 20, 35)
            put_text(frame, f"Repetitions: {state['repetitions']}", 20, 70, (0, 255, 0))
            if angle is not None:
                put_text(frame, f"Knee angle: {angle:.1f} deg", 20, 105)
            if body_ratio is not None:
                put_text(frame, f"Body position ratio: {body_ratio:.2f}", 20, 105)
            if trunk_lean is not None:
                put_text(frame, f"Trunk lean: {trunk_lean:.2f}", 20, 140)
            put_text(frame, f"Confidence: {confidence:.2f}", 20, 140, status_color)
            put_text(frame, state["message"], 20, 185, status_color, 0.85)
            put_text(frame, "Press Q to quit", 20, frame.shape[0] - 20, (220, 220, 220), 0.55)

            writer.writerow([session_id, time.time(), args.exercise, round(confidence, 3),
                             "" if angle is None else round(angle, 2),
                             "" if body_ratio is None else round(body_ratio, 3),
                             state["repetitions"], round(state["hold_seconds"], 2), state["message"]])
            log_file.flush()
            cv2.imshow("AI Movement Coach", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    log_file.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
