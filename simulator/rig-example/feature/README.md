# Number Window Demo

A fictional, hardware-free helper for the public Robot Rig tutorial. It accepts a reading when enabled and the reading meets the configured minimum. No motors or actuators are commanded.

## Setup and API

Use the selected helper in Robot Rig. Its default threshold is 2 demo units and it starts disabled until the generated initializer applies your enabled setting. The feature remains optional. The isolated API is `pluslib_extensions/number-window-demo/api.hpp`. A `Window(double threshold)` stores the minimum; `setEnabled(bool)` controls gating. `allows(double reading) const` returns true when enabled and reading is at least the threshold. The comparison includes equality.

## Tune and verify

These are arbitrary demo units, not a real sensor calibration. Try a threshold of 5 and enable the check. Readings of 6 and 4 must respectively pass and fail. At exactly 5 the check passes; when disabled all readings fail. The native case uses two independent readings so the proof fails if either the threshold override or the generated initialization gets lost.

## Provenance and limits

Original fictional SDK example, under the SDK license. A fresh include and object construction alone do not enable this feature; no hardware validation is claimed.
