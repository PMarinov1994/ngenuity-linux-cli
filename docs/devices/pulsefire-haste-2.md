# Pulsefire Haste 2

| | |
|---|---|
| USB | wired `03f0:0b97`; vendor interface 2, usage page `0xff90` |
| Protocol | [universal](../protocol/universal.md); device-information query confirmed by a contributor |
| ngenuity-linux-cli status | **untested** beyond detection and status, built from NGENUITY's decompiled configuration |
| ngenuity name | `pulsefire-haste-2` |

A contributor reported successful detection and status using local changes to version 2.0.0
([issue #2](https://github.com/PMarinov1994/ngenuity-linux-cli/issues/2)). Configuration commands
and onboard saving still need hardware testing.

## Capabilities (from NGENUITY's configuration)

- DPI 200–26000 in steps of 50, up to 5 stages
- polling rate 125 / 250 / 500 / 1000 / 2000 / 4000 / 8000 Hz; lift-off 1 mm / 2 mm
- buttons: left, right, middle, back, forward, dpi
- 1 RGB LED; software effects: solid, breathing, alternating, confetti, wave, sunrise

## Supported commands

| Command | Use | Status |
|---|---|---|
| `10 01` → `11 01` | device information | confirmed by contributor with local changes |
| `52 01` → `53 01` | connected / asleep (wireless models) | untested |
| `50 02` → `51 02` | battery (wireless models) | untested |
| `32 01` / `32 02` | DPI table and polling rate | untested |
| `36 01` / `36 02` | lift-off | untested |
| `20 01`–`20 05` | button remapping | untested |
| `40 01` / `40 02` | brightness | untested |
| `44 02` | live colour | untested |
| `44 03`, `44 04`, `42 02` / `42 03` | lighting effects | untested |

To test this model, follow "Testing untested hardware" in the [README](../../README.md).
