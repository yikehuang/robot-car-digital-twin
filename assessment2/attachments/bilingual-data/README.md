# Bilingual data / 中英双语数据

These reading copies accompany the [original workbooks, code, logs and videos](../README.md).

以下对照表配合[原始工作簿、代码、日志和视频](../README.md)阅读。

| Folder / 目录 | Contents / 内容 |
| --- | --- |
| [paper-and-calibration](paper-and-calibration/) | Original paper readings, external measurement method and calibration sheets / 纸面原始读数、外测方法和标定表 |
| [comparison](comparison/) | Square actions, closure, calibration, CSV index and CCW retest / 方形逐段对比、闭合、标定、CSV 索引及逆时针补测 |
| [raw-telemetry](raw-telemetry/) | Two raw computer logs used for model fitting and evaluation / 用于模型拟合与验证的两份原始电脑日志 |
| [archived-trials](archived-trials/) | Complete logs, per-trial excerpts, inferred candidates and retests / 整份日志、逐次试跑片段、推测候选及补测 |
| [indices](indices/) | Paper-to-log matches, inferred matches, trial index and CSV field dictionary / 纸面配对、推测配对、试跑索引及字段字典 |
| [model-and-results](model-and-results/) | Autonomous simulation, PWM replays, model ablation and action-boundary comparisons / 独立仿真、PWM 回放、模型消融及动作边界对比 |
| [video-evidence](video-evidence/) | Video index, screen-to-CSV correspondences and companion logs / 视频索引、屏幕与 CSV 的对应关系及配套日志 |

## Reading the data / 数据读法

The telemetry copies add bilingual headings while retaining original row order, numeric strings and state flags. Reproduction scripts use the original files and headers. Spreadsheet exports keep the original readings, blank entries and cached formula results. Paths and source lines refer to the original archives. CSVs use UTF-8 with a BOM for Excel.

遥测阅读版添加双语表头，并保持原始行序、数值字符串和状态码。复现实验的脚本使用原始文件和表头。工作簿导出保留原读数、空白及公式缓存结果。路径和源行号均指向原始资料包。CSV 使用带 BOM 的 UTF-8，便于 Excel 显示中文。

The original archive stores whole captures in original/ and cited excerpts in per_trial/. INDEX.csv maps workbook rows to source files, line ranges and trial IDs. Rows A10:G25 of the clockwise onboard sheet show action-level records for the two laps summarised in A6:G7.

原始资料包的 original/ 存放整份日志，per_trial/ 存放引用片段，INDEX.csv 对应工作簿行、源文件、行范围和试跑号。顺时针车载日志表的 A10:G25 是 A6:G7 所列两圈的逐段记录。

Inferred square matches compare straights, signed heading changes and turn magnitudes. Their RMSE components are scaled by 3 mm, 2° and 2°, respectively. A smaller similarity distance indicates a closer candidate. Closure is excluded because the paper and onboard reference points differ. The clockwise ranking excludes logs recorded after the paper data were archived. Inferred matches need independent trial evidence. The confirmed CCW retest reuses the original CCW lap 1 paper readings, which count once.

方形推测配对使用直行距离、有符号航向变化和转角幅值，其 RMSE 分别按 3 mm、2° 和 2° 缩放。相似度距离越小，候选越接近。由于纸面和车载里程计参考点不同，闭合位置不参与排序。顺时针排序排除纸面归档后采集的日志。推测配对需用同一次试跑的独立证据核实。已确认的逆时针补测沿用原逆时针第 1 圈纸面读数，纸面样本只计一次。

| Log value / 日志值 | English | 中文 |
| --- | --- | --- |
| CW / CCW | Clockwise / counterclockwise | 顺时针 / 逆时针 |
| state 0 / 1 / 2 / 3 / 4 | Waiting / running / complete / stopped / paused | 等待 / 运行 / 完成 / 终止 / 暂停 |
| waiting / straight / turn / settling | Waiting / straight motion / turning / settling | 等待 / 直行 / 转弯 / 稳定中 |
| step_complete / complete | Action complete / run complete | 单步完成 / 试跑完成 |
| left_stalled / remote_stop | Left wheel stalled / remote stop | 左轮停滞 / 远程停止 |

[Group video / 小组视频](https://youtu.be/Ea2cmVQNnlc) · [Original CCW demonstration / 逆时针演示原片](../CCW_Robot_and_Digital_Twin.mp4)

Figure 1 uses stills at 0.5, 4.5 and 10.5 s. The exact trial ID for that clip is unverified. Two historical screen clips were matched to telemetry at three timestamps each. Historical overhead clips document physical motion, with the exact trials and camera scale unverified.

图 1 采用 0.5、4.5 和 10.5 秒的截图，具体试跑编号尚未核实。两个历史录屏各用三个时间点与遥测核对。历史俯拍展示实车运动，具体试跑和相机比例仍未核实。
