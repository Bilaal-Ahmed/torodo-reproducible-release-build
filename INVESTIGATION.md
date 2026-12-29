# Task 2: Reproducible Release Build

## Production investigation

Two different archives were uploaded under the same
release name, kathavan-api-2.14.0.tar.gz.

### Upload 1

SHA-256:
a24028e9b1588e15362e6880b4878a250357be8dc64ea23181ac9b547e326735

Production comparison:
- Same hash: 3
- Different hash: 28
- Only in artefact: 2
- Only on server: 1

Extra files:
- config/local-overrides.json
- tests/__pycache__/test_app.cpython-310.pyc

### Upload 2

SHA-256:
607c90e4d0dad15c25f5fe59b4458882531de9507f266d3e0b1896a15089848f

Production comparison:
- Same hash: 31
- Different hash: 0
- Only in artefact: 0
- Only on server: 1

The additional server file is .deployed.

### Conclusion

Upload 2 is the production release because all 31
files in the archive match the production SHA-256 list.

The team chat identifies upload 1 as Lipsa's laptop
upload at 18:44 and upload 2 as the CI upload at
18:51. Production was deployed at 19:05.

## Reproducibility investigation

The original build generated a changing timestamp
using datetime.datetime.now().astimezone().

The build also generated a random UUID and recorded
machine-specific metadata.

The original two build hashes were different.

## Repair

The timestamp was changed to the documented
2.15.0 release date:

2026-12-10T00:00:00+05:30

Two subsequent builds produced identical timestamps.

The archive hashes remained different because
other non-deterministic metadata remains.

## Conclusion

The timestamp issue has been repaired and verified.
Full cross-platform reproducibility requires further
work beyond this certificate-required exercise.
