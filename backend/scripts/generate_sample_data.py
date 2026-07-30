"""
Generates realistic simulated test data: devices, suites, test runs, and steps
across the failure modes we're modeling (thermal, calibration, RF/signal,
firmware, power, intermittent, mechanical).

Run with:  python manage.py shell < scripts/generate_sample_data.py
(or wrap as a management command — TODO Phase 1 follow-up)

TODO Phase 1 (next): implement using `factory-boy` factories so the same
factories double as fixtures for pytest. Plan:
  - DeviceFactory: realistic serials + device_type + revision spread
  - TestSuiteFactory: "Thermal Qualification", "RF Conformance", "Power-On Self Test", etc.
  - TestRunFactory + TestStepFactory: weighted random pass/fail, with failure
    reasons/log excerpts drawn from per-category templates so the AI classifier
    has realistic, varied input to work with.
"""
