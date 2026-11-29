# Evidence map for the one-page report

All measurement files are preserved in `data/`, with original basenames and unchanged bytes. The manifest records SHA-256 values; condition sidecars and serial transcripts accompany CSVs. Original local path fields inside sidecars remain historical metadata, not portable paths.

## Initial position series

Use all `data/reflectance_202610*_h15_strip18p5_*_edge_scan.csv` files whose names do not contain `_reverse_`. There are 16 batches, 15 nominal positions and 2571 rows. Figure 1 uses the first centre batch in the connected profile and plots the second centre batch separately as an open diamond, with its own min--max bar. No centre average is substituted into the plotted profile.

Recorded acquisition order was centre, negative-side positions from -20 to -2 mm, centre recheck, then positive-side positions from +2 to +20 mm. This was not one uninterrupted monotonic traverse. Connecting points in spatial order is for display only; position and time-dependent changes remain confounded.

- The negative-side and centre batches were labelled 20261012; positive-side batches were labelled 20261013. These are original run identifiers, not a claim that all timestamps share the same local calendar day.
- The source file `reflectance_20261012_h15_strip18p5_center_01_edge_scan.csv` has 160 rows; the centre recheck has 161.
- Endpoints: the `neg20_01` and `pos20_01` CSVs.
- Side difference at 8 mm: `neg8_01` and `pos8_01` CSVs, subtraction performed before rounding.

## Repeatability plot

Figure 2 uses the following separate acquisition batches in their recorded sequence, all at nominal x = -10 mm. The last batch is a stationary reread, not an independent repositioning:

1. `reflectance_20261012_h15_strip18p5_neg10_01_edge_scan.csv`: initial position series, mean 919.4099378882.
2. `reflectance_20261013_h15_strip18p5_neg10_reverse_01_edge_scan.csv`: reverse stage, mean 821.25.
3. `reflectance_20261013_h15_strip18p5_neg10_reverse_02_edge_scan.csv`: re-place 1, mean 822.5155279503.
4. `reflectance_20261013_h15_strip18p5_neg10_reverse_03_edge_scan.csv`: re-place 2, mean 791.25.
5. `reflectance_20261013_h15_strip18p5_neg10_reverse_stationary_01_edge_scan.csv`: no intentional movement, mean 791.3043478261.

The six reverse keypoint batches are retained in full but not described as a second complete traverse. Additional repeated batches are not pooled into the first profile. Figure-generation code exports `analysis/figure-source-summary.csv`, retaining per-file hashes, counts, means and extrema.

The Figure 2 axis includes the actual minimum of 725 in the last two batches. A plotting assertion prevents the recorded min--max bars from being cropped. Numerical readings remain unchanged.

## Signal scale

The course reflectance page describes the reported sensor quantity on an RC discharge-time scale in microseconds. Figures label this as nominal microseconds because the course introduction also states that middleware modifies surface readings. No independent calibration of the interface values to physical RC timing or reflectance has been performed. The report concerns the middleware-reported subsystem, not isolated transducer physics.

## Software provenance and limitations

- `capture/acquire_reflectance_static_usb.ps1` is an unchanged copy of the current project acquisition script. It archives serial lines and CSV rows, records operator-entered position metadata and checks stationary telemetry. It does not measure physical placement or prove sensor snapshot freshness.
- `firmware-current/` is a current source snapshot from `robot-programs/SquareLineFollower/`. Its Controller.cpp publishes the matching USB_SAMPLE fields. Exact source-to-binary correspondence at historical acquisition time is not established by this copy, and must not be claimed as verified.
- `analysis/make_figures.py` was created for this focused report. It computes the figures from original CSVs rather than changing or synthesising observations.

## Course sources

- Current official layout: Blackboard > SEMTM0043_2026_TB-1 > Unit Information and Resources > Individual Technical Report Template; original archive retained in the main project knowledge-base.
- Exercise context: https://semtm0043-42.github.io/reflectance.html
- Individual-phase context: https://semtm0043-42.github.io/phase-1.html
- Middleware context: https://semtm0043-42.github.io/course-introduction.html

## AI assistance

ChatGPT/Codex assisted with acquisition planning, analysis code, interpretation, report drafting and LaTeX layout. The student must independently check the account and calculations, understand the evidence and confirm assessment-specific permission. No assertion of completed author verification is made.
