# Pulsefire Haste 2 S

| | |
|---|---|
| USB | 2.4 GHz receiver `03f0:0bb8`, interface 02, usage page `0xff90`, usage `0xff00` |
| Protocol | [universal](../protocol/universal.md), partially verified |
| ngenuity-linux-cli status | Receiver detection verified on CachyOS. Full configuration remains untested. |
| ngenuity name | `pulsefire-haste-2-s` |

## Capabilities (from NGENUITY's configuration)

- DPI 200–26000 in steps of 50, up to 5 stages
- polling rate 125 / 250 / 500 / 1000 Hz; lift-off 1 mm / 2 mm
- buttons: left, right, middle, back, forward, dpi
- 1 RGB LED; software effects: solid, breathing, alternating, confetti, spectrum, wave, sunrise

## Supported commands

| Command | Use | Status |
|---|---|---|
| `10 01` → `11 01` | device information | read verified |
| `52 01` → `53 01` | connected / asleep (wireless models) | read verified |
| `50 02` → `51 02` | battery (wireless models) | read verified |
| `32 01` / `32 02` | DPI table and polling rate | read verified |
| `36 01` / `36 02` | lift-off | read verified |
| `20 01`–`20 05` | button remapping | read verified |
| `40 01` / `40 02` | brightness | live and saved reads and writes verified |
| `44 02` | live colour | verified with paired reports |
| `42 02` / `42 03` | Solid preset | live and saved writes and readback verified |
| `44 03`, `44 04` | FrameLight upload | untested |

To test this model, follow "Testing untested hardware" in the [README](../../README.md).

## Receiver observations (firmware 4.1.0.7)

The vendor descriptor starts with `06 90 ff 0a 00 ff a1 01`. Interface 03 is a separate
LampArray. A single range update there produced only a brief flash.

A standalone Linux test reproduced the Windows traffic with 64-byte, zero-padded output
reports. It sent `40 01 00 00 19` once for 10% brightness, then `44 01 01` followed by
`44 02 00 00 ff 40 00` about 24 times per second. The wheel stayed orange for ten seconds.
The normal DPI stage indicator appeared during streaming. The previous rainbow effect
returned when streaming stopped. Whether the first report of each pair is required is
unknown. The CLI's single-report stream still needs a separate test.

With the mouse reported asleep, the receiver acknowledged sensor queries for both slots
with `ff 01` but returned no `37 02` sensor data. An acknowledgement alone does not
confirm the lift-off setting.

With the mouse awake, both live and saved profile reads succeeded. Both returned
four enabled DPI stages, 1000 Hz, low lift-off (1 mm), default button assignments
and Color Cycle at 100% brightness. Sensor queries `36 02 00` and `36 02 01` each
returned `37 02` followed by zeros. The live orange stream did not replace the
stored lighting effect.

## Onboard Solid preset

A separate Linux test used the 2.4 GHz receiver to set the native Solid preset
(mode 1, one colour) to `#FF4000` and brightness to 10% in slot 0, then slot 1.
The initial live write did not produce the expected `43 02` acknowledgement.
Independent queries for both slots returned these report prefixes:

| Query (slot 00 or 01) | Reply |
|---|---|
| `42 03 <slot>` | `43 03 01 00 00 00 01 ff 40 00` |
| `40 02 <slot>` | `41 02 19` |

The owner confirmed that the wheel stayed orange after switching the mouse off
and on and also in Bluetooth mode, without a running colour stream. Brightness
was read back before the power cycle. Configuration over Bluetooth and wired USB
remains untested. This test used the native preset independently of the CLI's
`lighting solid` command, which uploads a FrameLight sequence.
