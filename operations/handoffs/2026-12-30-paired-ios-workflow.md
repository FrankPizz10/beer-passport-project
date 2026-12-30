# Paired iOS workflow handoff

## Objective worked on

Resolve the D3f screenshot mismatch workflow, separate Frank and Codex
simulator sessions, and improve the next chat's handoff.

## Changes actually made

Mobile launchers reserve explicit devices, isolate Metro and native caches,
and borrow shared services. The verifier checks the selected account and
resolves the synthetic category by name. Capture waits for the expected
text on consecutive primary display frames. The hub reports session
identity and protects shared services while simulator leases exist.

## Repositories, branches, and commits involved

- [Mobile PR 108](https://github.com/FrankPizz10/beer-passport/pull/108):
  `codex/mobile-simulator-workflow`, `ec7ca295`.
- [Hub PR 59](https://github.com/FrankPizz10/beer-passport-project/pull/59):
  `fix/paired-mobile-service-guards`, implementation `c5ca8bb2`.

## Tests and results

- Local `./bp check mobile`: passed, including 240 Jest tests.
- Local hub `python3 -B -m unittest discover -s scripts -p test_bp_cli.py`:
  65 passed.
- iOS 27.2: iPhone 18 Pro Max and 17e ran together on ports 8081 and 8082.
  Codex passed Home, category and Beer Detail flows. Light and dark captures
  showed Local Demo IPA. The original text size and appearance were restored.
- CI results are linked from the PRs.

## Decisions made

Use separate explicit device leases and synthetic accounts. Paired launchers
require existing local services and leave their ownership unchanged.

## Outstanding issues and risks

The original splash mismatch has no confirmed cause. The selected Xcode
lacked Simulator.app; DeviceHub and CoreSimulator worked. Android native
verification remains deferred. The 17e's original accessibility text size
made the Home smoke assertion fail; standard text size passed.

## Next recommended action

Frank reviews both PRs. After merging, fetch the mobile integration head,
check `./bp status`, `./bp services` and `./bp doctor mobile`, and follow
the mobile README's paired launch instructions.
