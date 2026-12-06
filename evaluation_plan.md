# Evaluation plan

## Current status

- `data/development/knee_dev_01.mov` is available as a knee development recording.
- `data/development/knee_dev_02.mov` is a second knee development recording with a more frontal camera position.
- `data/development/sitstand_dev_01.mov` is available as a sit-to-stand development recording.
- `data/development/sitstand_dev_02.mov` is a second sit-to-stand development recording.
- `data/development/sitstand_dev_03.mov` is a third sit-to-stand development recording with additional camera-distance variation.
- `data/development/shoulder_dev_01.mov` and `data/development/shoulder_dev_02.mov` are available as shoulder development recordings.
- The original rule-based baseline processed 405 frames and detected 2 knee-extension repetitions.
- Across the three knee development videos, the knee thresholds were calibrated to 125° (bent) and 130° (extended).
- Replaying the extracted angle streams with this single fixed counter gives 5, 7, and 3 repetitions, matching the manual labels. This remains a single-person development result, not a final accuracy result.
- The first sit-to-stand run initially detected 4 repetitions. A 3-frame smoothing/debounce rule calibrated across both development videos now gives 5 repetitions on the first and 7 on the second.
- The third sit-to-stand development video produced 3 repetitions against a manual count of 4. Thresholds that fit this recording alone reduce performance on the first two, so this is recorded as a camera-distance/tracking limitation rather than a global parameter change.
- The knee final test video had a manual count of 5 and a system count of 6, an over-count of 1. No parameter changes were made after seeing this final-test result.
- The sit-to-stand final test video had a manual count of 5 and a system count of 6, an over-count of 1. No parameter changes were made after seeing this final-test result.
- The shoulder-raise final test video had a manual count of 5 and a system count of 3, an under-count of 2. No parameter changes were made after seeing this final-test result.
- The initial shoulder-raise run detected 4 repetitions; after calibrating the down/up thresholds to 45°/120°, replaying its extracted angle stream gives 5 repetitions.
- The second shoulder development video was then evaluated without changing parameters: system count 8, manual count 8.
- The demonstrator must first enter the true manual count; only then should thresholds be adjusted.

## Workflow

1. Use the development recordings and manual counts to adjust thresholds in `exercise_logic.py`.
2. Freeze the thresholds before collecting final test videos.
3. Record one new final-test video for each exercise.
4. Run each final video through the localhost UI.
5. Compare system counts with manual counts in `results/evaluation/manual_labels.csv`.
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
