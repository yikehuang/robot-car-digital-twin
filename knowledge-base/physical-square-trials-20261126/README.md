# 顺时针正方形实测 / Clockwise square measurements

Source: user-supplied 数据表.xlsx, Sheet1 A1:J6, imported on 26 November 2026. Original workbook SHA-256: `590be8bce1f85f5f9d7e4421bd332e4a789cdace1146d3549ba64059fea9572e`.

- [原始单元格 / Source cells](source_cells.csv) retains the worksheet cell values, including empty trial 4 and 5 placeholders. Sheet2 and Sheet3 contained no observations. The export carries cell values without workbook author metadata.
- [结构化数据 / Normalised trials](trials.csv) contains the three recorded trials, one row per run. Endpoint x/y values retain their original signs and are interpreted as end-minus-start offsets. The sheet gives no axis orientation. Closure is Euclidean distance from the start, `hypot(dx,dy)`.
- Straight lengths are in mm. Left drift is reported as positive degrees. “完全直线” is encoded as reported zero drift, with measurement resolution unspecified. Trial 3, third straight, omits the degree symbol in the source. The numeric value 3.5 is treated as degrees based on the column's other values. Turns are positive clockwise angle magnitudes.
- Sampling dates, measurement instrument, matching telemetry trial IDs and measurement uncertainty are unspecified. These worksheet observations are kept separate from firmware odometry and old replay traces. There is no assumed row-to-row pairing with historical runs.

| Trial | Reported endpoint offset (mm) | Closure distance (mm) |
|---|---|---:|
| 1 | (5, −2) | 5.39 |
| 2 | (4, −2.5) | 4.72 |
| 3 | (1.5, −2.5) | 2.92 |

Across the 12 recorded straight segments, distance ranges from 202 to 205 mm and averages 203.33 mm. Across the 12 turns, magnitude ranges from 90.5° to 93° and averages 91.88°. These describe the observations in this sheet. Compare them with the 200 mm and 90° commands as an evaluation baseline. Independent position and heading observations at segment boundaries can be used to validate future tuning.

[本机参数与来源 / Robot parameter provenance](../robot-parameter-profile.md) · [分段运行说明 / Square Pause](../../docs/SQUARE_PAUSE.md)
