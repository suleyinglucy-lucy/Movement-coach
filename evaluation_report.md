# AI Movement Coach: Short Evaluation Report

## Aim

This pilot evaluated a localhost webcam/video prototype for three physical-therapy-style exercises: seated knee extension, sit-to-stand, and standing shoulder raise. MediaPipe Pose Landmarker provided body landmarks. Simple rule-based state machines then estimated joint/body angles and counted repetitions. The model was not retrained.

## Procedure

Development videos were used to calibrate thresholds and tracking logic. The parameters were then frozen before testing. One demonstrator supplied all recordings. Repetition labels were manual counts; frame-by-frame labels were not created.

## Results

### Development recordings

After calibration, the development replay results were:

| Exercise | Videos | Manual counts | System counts | Exact video matches |
|---|---:|---:|---:|---:|
| Seated knee extension | 3 | 5, 7, 3 | 5, 7, 3 | 3/3 |
| Sit-to-stand | 3 | 5, 7, 4 | 5, 7, 3 | 2/3 |
| Shoulder raise | 2 | 5, 8 | 5, 8 | 2/2 |
| **Total** | **8** | — | — | **7/8 (87.5%)** |

The development results are calibration results and should not be interpreted as independent accuracy.

### Final recordings

| Exercise | Manual count | System count | Error | Outcome |
|---|---:|---:|---:|---|
| Seated knee extension | 5 | 6 | +1 | Over-count |
| Sit-to-stand | 5 | 6 | +1 | Over-count |
| Shoulder raise | 5 | 3 | −2 | Under-count |

The final exact repetition-count accuracy was **0/3 sets (0%)**. Therefore, this pilot did not meet the suggested project goal of at least 95% exact repetition counts. The result is useful as a feasibility demonstration, not as evidence of clinical validity.

## Observed limitations and failures

- All recordings came from one demonstrator, so inter-person generalization was not tested.
- The final sample contained one test set per exercise, which is too small for a reliable performance estimate.
- Camera position and distance affected tracking. More frontal knee views and videos where the demonstrator moved closer to the camera caused missed or unstable repetitions.
- The sit-to-stand body-ratio measurement was sensitive to camera distance and temporary pose jitter.
- Shoulder counting under-counted the final set by two repetitions.
- No independent goniometer/reference angle measurements were collected, so mean joint-angle error could not be calculated.
- No physical therapist assessment comparison, formal lighting/camera-position experiment, or feedback-latency measurement was completed.
- The uploaded-video analysis and live webcam demo use the same rule-based backend, but the final count evaluation was performed on recorded videos for repeatability.
- Feedback is withheld when pose confidence is too low; nevertheless, a low-confidence or changing viewpoint can still produce an incorrect count.

## Conclusion

The prototype successfully demonstrates on-device pose tracking, live feedback, angle display, and repetition counting through a localhost interface. It performed consistently on most development recordings but produced counting errors on all three final test sets. The main next steps are multi-person testing, more controlled side/front camera placement, independent angle references, latency measurement, and a larger held-out test set. The system should be presented as a proof-of-concept and not as a clinical assessment or treatment tool.
