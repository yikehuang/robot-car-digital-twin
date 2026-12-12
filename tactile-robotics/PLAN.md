# Experiment log and next test

## 7 December 2026 · Completed separately

- **Surface correction.** A fixed chair image supplied 4,432 possible reference residuals. The notebook samples five without replacement per trial using seed 42. The first one, three or five points give paired comparisons. A spatially separate set of 4,309 pixels measures axial error.
- **Approach planning.** A three-joint simulated arm approaches the red target around a green obstacle. A known table distance sets scale. The original scene checks path geometry independently of the estimated boxes.

The chair and arm experiments have different scenes and metrics. The chair correction has not yet been applied to the arm.

## Proposed experiment · Does contact feedback improve approach accuracy?

1. Freeze a set of target poses and camera views in MuJoCo. Record a vision-only estimate before reading any simulated contacts.
2. On each pose compare 0, 1, 3 and 5 sampled surface points. Keep evaluation points separate and hold the planner seed, obstacle bounds and target geometry fixed.
3. Test ideal measurements first. Then vary contact noise and calibration offsets independently. Record every failed plan.
4. Compare paired changes in axial error, 3D localisation error and final approach error. Report planning failures and sampled minimum clearance separately.
5. Check whether the correction transfers across surfaces and viewpoints. Physical sensor calibration and closed-loop insertion remain later milestones.

Suggested per-run fields are scene ID, camera ID, seed, contact count, noise level, signed correction in mm, target error in mm, approach error in mm, planning status and minimum sampled gap in mm. No measurements for this proposed test have been collected in this release.
