# 小车参数与来源 / Robot parameter provenance

The controller and twin settings below describe this project's Square Pause variant. Use the listed provenance when comparing values with the physical robot.

| Parameter | Value | Source and status |
|---|---|---|
| Platform | Pololu 3pi+ 32U4 with StampC3, CHA03A chassis | Course platform and observed chassis mark. Motor gearing and main PCB revision remain unverified for this individual car. |
| Nominal wheel diameter | 32 mm | Manufacturer specification. Effective rolling diameter under load remains unmeasured. |
| Controller/twin wheel radius | 16.10 mm | Existing controller and twin configuration. Map estimator uses nominal 16.00 mm. |
| Wheel separation | 83.6 mm | Existing controller, twin and map configuration. Physical spacing remains unverified. |
| Counts per wheel revolution | 358.3 | Existing controller conversion. Pololu gives 358.3 for its 30:1 example. Confirm the motor variant before treating this as a measured value. |
| DN1–DN5 lateral offsets from DN3 | +30, +10, 0, −10, −30 mm | Nominal drawing, left positive. |
| DN1–DN5 forward offsets from DN3 | −13.5, −1.5, 0, −1.5, −13.5 mm | Nominal drawing, forward positive. |
| Axle midpoint to DN3 | Approximately 30 mm forward | Operator estimate used by the map geometry. |
| Path command | Four 200 mm sides and four 90° clockwise turns | Firmware targets. The experiment sheet reports achieved lengths and turn magnitudes separately. |
| Controller update and settle | 10 ms update, 250 ms settling | Square Pause code. Normal closed-loop PWM magnitudes are restricted to 40–85 while driving. |
| Model wheel gain | L forward 0.00867624, R forward 0.01119120, R reverse 0.01068616 counts/ms/PWM | Historical V2 fit. The model assumes left reverse equals left forward. These settings have not been independently validated on the replacement board's vehicle. |
| Model response constants | Driven 77.32 ms, zero-command 10.48 ms | Historical fit to sampled PWM and encoder increments. |

Sources: [firmware settings](../robot-programs/StampC3_SquarePause/Controller.h), [wheel controller](../robot-programs/StampC3_SquarePause/WheelSpeedControl.h), [twin calibration](../robot-programs/DigitalTwin_SquarePause/ModelCalibration.pde), [historical fit](square-corner-fix-20261112/fit.json), [map geometry](../sensor_map/geometry.example.json), [official hardware archive](official-pololu-20261112/README.md), [Pololu encoder documentation](https://www.pololu.com/docs/0J83/5.4).

On 22 November 2026, a 120 ms paired PWM 200 bench test recorded encoder increments of left 0 and right +303, followed by an acknowledged stop. Other runs showed left motion, so the left response was intermittent. The cause remains unverified. Do not treat these tests as healthy motor identification or use the spreadsheet trial labels to associate them.
