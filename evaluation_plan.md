# Evaluation plan

## Current status

- `data/development/knee_dev_01.mov` is an initial development recording.
- The current rule-based analyzer processed 405 frames and detected 2 knee-extension repetitions.
- The manual count must be filled in by the demonstrator; the system result must not be treated as ground truth.

## Workflow

1. Use development recordings to adjust thresholds in `exercise_logic.py`.
2. Freeze the thresholds.
3. Record one new final-test video for each exercise, with five deliberate repetitions.
4. Run each final video through the localhost UI.
5. Compare the system count with the manual count in `results/evaluation/manual_labels.csv`.
6. Record a separate screen capture of the live webcam UI as the working-demo deliverable.

## Minimal recording set

| File | Exercise | Purpose |
|---|---|---|
| `data/development/knee_dev_01.mov` | seated knee extension | development/calibration |
| `data/development/sitstand_dev_01.mov` | sit-to-stand | development/calibration |
| `data/development/shoulder_dev_01.mov` | standing shoulder raise | development/calibration |
| `data/final/knee_test_01.mov` | seated knee extension | final test |
| `data/final/sitstand_test_01.mov` | sit-to-stand | final test |
| `data/final/shoulder_test_01.mov` | standing shoulder raise | final test |

Each final video should contain five repetitions. Keep the person, camera, and lighting reasonably consistent. Do not tune thresholds using final videos.

## What counts as a label

The label is the human-observed answer for a video, such as `5` repetitions. Frame-by-frame annotation is not required for this small feasibility pilot.

