# Assessment 1 — DN3 surface reflectance / 个人作业：DN3 表面反射率

University of Bristol · SEMTM0043/42

| Material / 材料 | Description / 说明 |
| --- | --- |
| [Technical report source / 个人报告源码](main.tex) | English one-page report with [spatial response](figures/profile.pdf) and [placement repeatability](figures/repeatability.pdf) figures / 英文一页报告，含横向响应和重新摆放重复性两张图 |
| [Original data / 原始数据 ZIP](attachments/DN3_Original_Data.zip) | 25 USB acquisitions with 4,015 CSV readings, plus condition JSON and serial logs. The initial profile uses 16 acquisitions and 2,571 readings. / 25 批 USB 采集、4,015 行 CSV 读数，附条件 JSON 和串口日志。初始响应曲线用其中 16 批、2,571 行。 |
| [Paired placement data / 五组配对数据](attachments/DN3_Edge_Repositioning.zip) | Ten accepted placements at -10 and +10 mm (3,987 fresh readings). The excluded capture is retained under diagnostics/. / 含十批有效摆放的原始记录、五组配对汇总及被排除的诊断记录。 |
| [Acquisition and plotting code / 采集与绘图代码 ZIP](attachments/DN3_Acquisition_Code.zip) | USB capture script, plot generator and supporting StampC3 source snapshot. / USB 采集脚本、绘图脚本及 StampC3 参考源码。 |
| [Evidence map / 数据与图表对应关系](EVIDENCE.md) | Records the input files for both plots and documents measurement limitations. / 列出两张图对应的输入文件和测量限制。 |

## Reproduce the figures / 复现图表

For the two figures, unpack the original data and acquisition code ZIPs into the same directory. With Python and Matplotlib, run **python analysis/make_figures.py**. The two PDFs are written in **figures/**. Both archives contain a SHA-256 manifest so the original files can be checked. The StampC3 snapshot has not been matched to the exact capture-time build.

复现两张图时，将原始数据和采集代码两个 ZIP 解压到同一个目录。在安装了 Matplotlib 的 Python 环境中运行 **python analysis/make_figures.py**，两张 PDF 图会写入 **figures/**。两个压缩包均附有 SHA-256 校验清单。StampC3 参考源码尚未与采集时烧录的版本逐一核对。

The public report source excludes the student name and ID. / 公开版报告源码省略姓名和学号。
