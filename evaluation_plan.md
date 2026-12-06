# Evaluation plan

## Current status

- `data/development/knee_dev_01.mov` is the only development recording currently available.
- `data/development/sitstand_dev_01.mov` is now available as the second development recording.
- `data/development/shoulder_dev_01.mov` is now available as the third development recording.
- The original rule-based baseline processed 405 frames and detected 2 knee-extension repetitions.
- After comparing against the manual label of 5 repetitions, the knee thresholds were calibrated to 135° (bent) and 150° (extended).
- Replaying the extracted angle stream with the calibrated counter gives 5 repetitions. This remains a single-person development result, not a final accuracy result.
- The initial sit-to-stand run detected 4 repetitions; after calibrating the down threshold from 0.58 to 0.50, replaying its extracted body-ratio stream gives 5 repetitions.
- The initial shoulder-raise run detected 4 repetitions; after calibrating the down/up thresholds to 45°/120°, replaying its extracted angle stream gives 5 repetitions.
- The demonstrator must first enter the true manual count; only then should thresholds be adjusted.

## Workflow

1. Label the current knee development recording with its manual repetition count.
2. Use that development result to adjust knee thresholds in `exercise_logic.py` if needed.
3. Freeze the thresholds before collecting final test videos.
4. Record one new final-test video for each exercise, with five deliberate repetitions.
5. Run each final video through the localhost UI.
6. Compare system counts with manual counts in `results/evaluation/manual_labels.csv`.
7. Record a separate screen capture of the live webcam UI as the working-demo deliverable.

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
