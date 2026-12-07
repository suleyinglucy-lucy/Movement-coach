# AI Movement Coach

Local proof-of-concept for webcam/video feedback during physical-therapy exercises.

## Submission materials

- **Source code:** this repository
- **Evaluation report:** [evaluation_report.md](evaluation_report.md)
- **Evaluation plan:** [evaluation_plan.md](evaluation_plan.md)
- **Google Slides presentation:** [View the presentation](https://docs.google.com/presentation/d/1APGFnvID5mm5P51hD7nlXygnrLvO_E_y6IUClq854As/edit?slide=id.h2bc80ba61327cfb7_3_17#slide=id.h2bc80ba61327cfb7_3_17)
- **Manual labels:** [results/evaluation/manual_labels.csv](results/evaluation/manual_labels.csv)
- **Development, final test, and live demo videos:** [Google Drive video folder](https://drive.google.com/drive/folders/1v0ttVxLA3jbnvT9lca6q2i2rcTv8ZcIn)

The Google Drive folder contains the labeled development/final recordings and the final live-demo recording. Video labels are documented in `manual_labels.csv`; the labels include exercise, split, manual repetition count, and evaluation notes. Videos are kept outside GitHub because they are large and may contain identifiable participant images. Only consented recordings should be shared.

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

## Final submission checklist

- [ ] Run the localhost live demo and record the demonstration.
- [ ] Upload the live-demo video to the shared Google Drive folder.
- [ ] Upload the development and final test videos to the shared Google Drive folder.
- [ ] Confirm that the shared video folder is viewable by the instructor.
- [ ] Confirm that all videos are from consenting demonstrators.
