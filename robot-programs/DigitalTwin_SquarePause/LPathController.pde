/** Independent square-path feedback; never commands real hardware. */
class Controller_c {
  final float SIDE_MM=200.0f;
  // Match the firmware command calibration documented in docs/SQUARE_PAUSE.md.
  final float STRAIGHT_COMMAND_SCALE=200.0f/203.333333f;
  final float CLOCKWISE_HEADING_SCALE=90.0f/90.166667f;
  final float COUNTS_PER_REV=358.3f;
  final boolean straightCalibration=Boolean.getBoolean("square.straightCalibration");
  final boolean leftTurnCalibration=Boolean.getBoolean("square.leftTurnCalibration");
  final boolean rightTurnCalibration=Boolean.getBoolean("square.rightTurnCalibration");
  final boolean turnCalibration=leftTurnCalibration || rightTurnCalibration;
  final float calibrationTrackMm=Float.parseFloat(System.getProperty("square.calibrationTrackMm",leftTurnCalibration?"83.6":"83"));
  final String logPrefix=turnCalibration?(leftTurnCalibration?"LeftTurnCalibration_":"RightTurnCalibration_")+calibrationTrackMm+"mm_":
    straightCalibration?"StraightCalibration_":"SquarePause_";
  final int FIRST_MOTION_STAGE=turnCalibration?1:0;
  final int MOTION_STAGE_COUNT=turnCalibration?2:straightCalibration?1:8, TURN_DIRECTION=rightTurnCalibration?-1:1;
  int turnDirection=TURN_DIRECTION;
  final int WAITING=0, RUNNING=1, COMPLETE=2, ERROR_STOPPED=3;
  int signal=0, state=WAITING, stage=0, target=0;
  long lastUpdateMs=0, stageStart=0, settleStart=0, lastLeftTime=0, lastRightTime=0, lastWheelTime=0;
  int startLeft=0, startRight=0, lastLeft=0, lastRight=0, previousLeft=0, previousRight=0;
  boolean active=false, started=false, leftBraking=false, rightBraking=false;
  float runHeading=0,stageHeadingTarget=0;
  String reason="waiting";
  SquareWheelControl_c wheels=new SquareWheelControl_c();
  void reset() {
    signal=0; state=WAITING; stage=0; active=false; started=false;
    leftBraking=rightBraking=false; wheels.reset(); lastUpdateMs=0; reason="waiting";
  }
  int getSignal() { return signal; }
  void setSignal(int requested) {
    if(requested==0) { reset(); return; }
    if(signal==0) { signal=1; state=RUNNING; started=false; }
  }
  void stop(RobotSimulation_c robot, String why, int result) {
    robot.setMotorPWM(0,0); state=result; reason=why; active=false; stage=MOTION_STAGE_COUNT;
  }
  int leftCount(RobotSimulation_c robot) { return Math.round(robot.odometry.encoders.left); }
  int rightCount(RobotSimulation_c robot) { return Math.round(robot.odometry.encoders.right); }
  void resumeAfterHold(RobotSimulation_c robot) {
    wheels.reset();
    lastWheelTime=lastLeftTime=lastRightTime=robot.getMillis();
  }
  void beginStage(RobotSimulation_c robot, long now) {
    robot.motors.counterclockwiseRun=turnDirection>0;
    float headingScale=!turnCalibration && turnDirection<0 ? CLOCKWISE_HEADING_SCALE : 1.0f;
    stageHeadingTarget=runHeading+turnDirection*(float)(Math.PI/2)*headingScale*(stage%2==0?stage/2:(stage+1)/2);
    stageStart=now; lastLeftTime=lastRightTime=lastWheelTime=now;
    startLeft=leftCount(robot); startRight=rightCount(robot); lastLeft=lastRight=previousLeft=previousRight=0;
    wheels.reset(); leftBraking=rightBraking=false;
    float distance=stage%2==1 ? Math.max(0.0f,turnDirection*(stageHeadingTarget-robot.odometry.pose.theta))*robot.wheelSeparationMm/2.0f : SIDE_MM*(straightCalibration?1.0f:STRAIGHT_COMMAND_SCALE);
    target=Math.round(distance*COUNTS_PER_REV/(2.0f*(float)Math.PI*robot.wheelRadiusMm));
    active=true; reason=stage%2==1 ? "turn" : "straight";
    command(robot,60,60);
  }
  void command(RobotSimulation_c robot, int left, int right) {
    robot.setMotorPWM(left*(stage%2==1 ? -turnDirection : 1),right*(stage%2==1 ? turnDirection : 1));
  }
  void update(RobotSimulation_c robot) {
    long now=robot.getMillis();
    if(now-lastUpdateMs<10) return;
    lastUpdateMs=now;
    if(signal==0 || state!=RUNNING) { robot.setMotorPWM(0,0); return; }
    if(!started) { started=true; runHeading=robot.odometry.pose.theta; stage=FIRST_MOTION_STAGE; beginStage(robot,now); return; }
    if(!active) {
      if(now-settleStart>=250) {
        stage++;
        if(stage>=MOTION_STAGE_COUNT) stop(robot,"complete",COMPLETE);
        else beginStage(robot,now);
      }
      return;
    }
    int left=(leftCount(robot)-startLeft)*(stage%2==1 ? -turnDirection : 1);
    int right=(rightCount(robot)-startRight)*(stage%2==1 ? turnDirection : 1);
    float dt=(float)(now-lastWheelTime);
    wheels.observe(left-previousLeft,right-previousRight,dt);
    previousLeft=left;previousRight=right;lastWheelTime=now;
    if(left>lastLeft) { lastLeft=left; lastLeftTime=now; }
    if(right>lastRight) { lastRight=right; lastRightTime=now; }
    if(now-stageStart>=30000) { stop(robot,"stage_timeout",ERROR_STOPPED); return; }
    if(left< -3 || right< -3) { stop(robot,"encoder_direction_error",ERROR_STOPPED); return; }
    if(now-stageStart>=600 && (left<3 || right<3)) { stop(robot,"no_start",ERROR_STOPPED); return; }
    if((!leftBraking && left<target && now-lastLeftTime>=800) || (!rightBraking && right<target && now-lastRightTime>=800)) {
      stop(robot,"stalled",ERROR_STOPPED); return;
    }
    if(Math.abs(right-left)>160) { stop(robot,"count_gap_too_large",ERROR_STOPPED); return; }
    float rateSum=Math.max(0.0f,wheels.rateLeft+wheels.rateRight);
    boolean reached=stage%2==0
      ? target-(left+right)*0.5f<=wheels.brakeCounts(rateSum*0.5f)
      : turnDirection*(stageHeadingTarget-robot.odometry.pose.theta)<=rateSum*robot.odometry.mmPerEncoderCount/robot.wheelSeparationMm*wheels.coastMs;
    if(reached)leftBraking=rightBraking=true;
    if(leftBraking && rightBraking) {
      robot.setMotorPWM(0,0); active=false; settleStart=now; reason="settling"; return;
    }
    int[] pwm=wheels.commands(left,right,target,dt,stage%2==1,stage%2==1 && turnDirection<0,leftBraking,rightBraking,robot.odometry.pose.theta-stageHeadingTarget);
    if(now-stageStart<80) { if(!leftBraking && left<3)pwm[0]=60; if(!rightBraking && right<3)pwm[1]=60; }
    command(robot,pwm[0],pwm[1]);
  }
}
