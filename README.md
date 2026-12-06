# AI Movement Coach

Local proof-of-concept for webcam/video feedback during physical-therapy exercises.

## What this is

This is a local Python application. It can either:

- open the computer webcam for a live demonstration; or
- process a prerecorded video for development and final testing.

It currently supports seated knee extension, sit-to-stand, and standing shoulder raises. The application displays pose landmarks, confidence, joint angle or body-position ratio, repetition count, hold feedback, trunk-lean feedback for shoulder raises, and a warning when tracking is unreliable. It logs frame-level data to `results/session_log.csv`.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On the first run, `app.py` downloads the official lightweight MediaPipe Pose Landmarker model into `models/`. An internet connection is needed only for that first model download.

## Run the live webcam demo

```bash
python app.py --exercise knee
python app.py --exercise sitstand
python app.py --exercise shoulder
```

Press `q` to quit. The default camera is camera 0; try `--camera 1` if needed.

## Run a recorded test video

```bash
python app.py --exercise knee --video data/final/knee_extension_final.mp4
python app.py --exercise sitstand --video data/final/sit_to_stand_final.mp4
```

The application flips webcam frames for a natural mirror view but does not flip prerecorded videos.

## Run the localhost live webcam UI

```bash
python web_app.py
```

Then open `http://127.0.0.1:5000`. The home page now supports live browser-camera feedback: click `Start camera`, allow camera access, choose an exercise, and perform the movement. The recorded-video section remains available for repeatable evaluation. The manual count is the ground-truth label used for evaluation; it is not used to train MediaPipe.

## Evaluation protocol

Use separate `data/development/` and `data/final/` recordings. Tune thresholds using development recordings, then leave them unchanged for final recordings. Manually record repetition counts and several reference joint-angle measurements. Compare them with `results/session_log.csv`.

This is an engineering feasibility prototype, not a clinical device. Test only with a consenting adult demonstrator and do not use it as medical advice.

See [evaluation_plan.md](evaluation_plan.md) for the minimal development/final-test recording plan. Development recordings are used to tune thresholds; final recordings are held out for evaluation. The pretrained MediaPipe model is not retrained.

See [evaluation_report.md](evaluation_report.md) for the pilot results and limitations.
