# Hardline Threshold

This file is not the normative rules source.

The versioned Math Design Specification is:

../../../docs/backend-math/math-design-specification.md

Summary:

* 6-reel, 5-row scatter-pay tumbling game.
* 8 paying symbols, wild, scatter, and Hardline charge symbol.
* Free-spin awards use the explicit trigger and retrigger tables in the spec.
* Winning bonus tumbles and final-board charge symbols advance a bounded,
  persistent Hardline meter.
* Thresholds unlock a tier bonus; there is no final board-win multiplier.
* Total round win is capped at 5000x.

Any conflict between generated configuration, this summary, and the versioned
specification is a release-blocking defect.
