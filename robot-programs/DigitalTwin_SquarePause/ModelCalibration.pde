/** Separate motor-response fits for clockwise and counterclockwise runs.
 * See docs/SQUARE_PAUSE.md for fit provenance and validation.
 */
class ModelCalibration_c {
  final float wheelRadiusMm=16.10f, wheelSeparationMm=83.6f;
  final float leftForwardGain=0.008676238904f, leftReverseGain=0.008676238904f;
  final float rightForwardGain=0.01119120295f, rightReverseGain=0.01068616236f;
  final float responseTauMs=77.32465247f;
  final float coastTauMs=10.47762097f;
  final float ccwLeftForwardGain=0.009327114943f, ccwLeftReverseGain=0.009048443627f;
  final float ccwRightForwardGain=0.011398896359f;
  final float ccwResponseTauMs=71.649702542f, ccwCoastTauMs=10.864861713f;
}
