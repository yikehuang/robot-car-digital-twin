# Assessment 2 supporting files / 小组作业附件

[Bilingual data and field dictionary / 中英双语数据与字段字典](bilingual-data/)

Group video: [SEMTM0043 GROUP NAME: CLOSEAI](https://youtu.be/Ea2cmVQNnlc).

- Assessment2_Official_Code_and_Data.zip: robot firmware, Processing simulation, original telemetry, paper measurement records, data-matching indices, derived comparisons and scripts.
- Assessment2_Four_Videos_Evidence.zip: four original videos, two verified screen-to-CSV mappings and the corresponding telemetry. The overhead videos illustrate the physical motion; run identity and camera scale remain unverified.
- CCW_Robot_and_Digital_Twin.mp4: 11.08 s side-by-side demonstration of the physical robot and desktop digital twin during the counterclockwise square. Figure 1 shows cropped frame pairs at 0.5, 4.5 and 10.5 s, measured from the start of this clip.
- Robot_Trials_Comparison.xlsx: paper measurements and telemetry, with verified, inferred and unpaired records labelled.
- results/: compact CSVs for the model ablation, action boundaries, turns, replay metrics and the gain-only trajectory.

The November 28 run is the complete held-out comparison. November 26 trial 5 is scored through action seven because of a telemetry gap in its final turn. The older videos are supporting demonstrations. Start from the README inside the code and data archive for reproduction commands.

The supplementary CCW clip is the supplied MP4 byte for byte. Original filename: `4f09dbc5ff307ddd82d869a4a453c8a0.mp4`. SHA-256: `8ab976c385e8f6cb00b9fe65833a63507ab9c1a354a6d1f0dc51e49c8ea82613`. A specific CSV trial and frame-to-telemetry alignment have not been verified. The report uses the matched CSV logs and paper measurements for numerical results.

[GitHub report and evidence mirror](https://github.com/yikehuang/robot-car-digital-twin/tree/main/assessment2).
