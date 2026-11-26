import processing.core.PImage;

/** Regression check for paused telemetry and control commands. No socket I/O. */
public class SquarePauseSelfTest {
  static void check(boolean condition, String description) {
    if (!condition) throw new AssertionError(description);
  }

  static DigitalTwin_SquarePause.TCPTelemetry_c frame(DigitalTwin_SquarePause app,
      int trial, int stage, int state, String reason, long stamp, float x) {
    var sample = app.new TCPTelemetry_c();
    check(sample.parse(trial + ",CW," + stage + "," + state + "," + reason + ","
        + stamp + ",0,0," + x + ",0,0,0,0", 0), "Telemetry parse");
    check(sample.copy().motionStage == stage, "Stage survives a copy");
    return sample;
  }

  public static void main(String[] args) {
    var app = new DigitalTwin_SquarePause();
    var calibration = app.new ModelCalibration_c();
    var model = app.new RobotSimulation_c(calibration.wheelRadiusMm,
        calibration.wheelSeparationMm, new PImage(4, 4), 0, 0);
    var controller = app.new Controller_c();
    var session = app.new LiveSession_c(model, controller);
    session.accept(frame(app, 0, 0, 0, "waiting", 1000, 0));
    session.accept(frame(app, 1, 0, 1, "straight", 1100, 0));
    session.accept(frame(app, 1, 0, 4, "manual_pause", 1400, 40));
    check(session.hasRun && !session.frozen && session.stopElapsedMs < 0,
        "Pause is non-terminal");
    check(model.getMillis() == 300 && model.motors.left.pwm == 0, "Pause holds the model");
    int stage = controller.stage;
    int origin = controller.startLeft;
    session.accept(frame(app, 1, 0, 4, "manual_paused_ready", 5000, 42));
    session.advance();
    check(model.getMillis() == 300 && session.displayed.x == 42, "No model catch-up during pause");
    session.accept(frame(app, 1, 0, 1, "straight", 5100, 42));
    session.accept(frame(app, 1, 0, 1, "straight", 5200, 50));
    session.advance();
    check(model.getMillis() == 400 && controller.stage == stage && controller.startLeft == origin,
        "Continue preserves the simulation segment and excludes paused time");
    session.accept(frame(app, 1, 0, 4, "step_complete", 5250, 200));
    session.accept(frame(app, 1, 1, 1, "turn", 8000, 200));
    session.accept(frame(app, 1, 1, 4, "manual_pause", 8100, 200));
    session.accept(frame(app, 1, 8, 3, "control_timeout", 10000, 200));
    check(session.frozen && session.stopReason.equals("control_timeout") && model.getMillis() == 550,
        "Timeout while paused closes the run without advancing its model");

    var remote = app.new RemoteControlClient_c("0123456789abcdef0123456789abcdef");
    String nonce = "0123456789abcdef";
    check(remote.receive("CTRL HELLO " + nonce + " SQUARE_REMOTE_V3") == null,
        "Original V3 is not paired by the pause client");
    check(remote.packet("RESUME") == null, "Cannot continue before authentication");
    check(remote.receive("CTRL HELLO " + nonce + " SQUARE_PAUSE_V1").startsWith("AUTH "), "Pause handshake");
    remote.receive("CTRL READY " + nonce);
    check(remote.packet("PAUSE").equals("PAUSE " + nonce + " 1\n"), "Pause packet");
    check(remote.packet("RESUME").equals("RESUME " + nonce + " 2\n"), "Continue packet");
    remote.disconnect();
    check(remote.packet("RESUME") == null, "Disconnect clears control");
    System.out.println("PASS: pause clock, preserved segment, terminal stop, protocol separation and commands");
  }
}
