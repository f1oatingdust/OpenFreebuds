# HUAWEI FreeBuds SE 3

Protocol: Huawei SPP, port 1 (RFCOMM channel 1, SDP service name `COM5`)

Tested on real hardware: model `BTFT0016L`, hardware `Kila`, firmware `1.0.1.203`.

## Features

- Fetch device information and battery level: ✅
- Set double-tap action: ✅
  - Available codes: `-1` (off), `0` (assistant), `1` (pause), `2` (next), `7` (prev)
  - w/ in-call option (`0` answer, `-1` off)
- Set triple-tap action: ✅
  - Available codes: `-1` (off), `2` (next), `7` (prev)
  - No in-call option (param 4 writes are silently ignored)
- Set long-tap action: ✅
  - Available codes: `-1` (off), `18` (volume up), `19` (volume down)
  - w/ in-call option (`0` answer, `-1` off)
  - No ANC cycling — SE 3 has no ANC
- Equalizer: ✅
  - 4 built-in presets (`1` default, `2` hardbass, `3` treble, `9` voices), hardcoded
  - No custom presets (device reports no custom mode storage)
- Low-latency mode: ✅

## Not supported by hardware

These commands are part of the Huawei SPP protocol but the SE 3 firmware never
answers them, so the driver doesn't attach handlers for them:

- ANC mode (`0x2b2a`/`0x2b04`) and long-tap ANC split (`0x2b19`/`0x2b18`)
- Auto pause (`0x2b11`/`0x2b10`)
- Swipe gestures (`0x2b1f`/`0x2b1e`)
- Dual connect (`0x2b2f`)
- In-ear detection state (`0x2b28`)

## Protocol notes

Unlike older models, the SE 3 uses the **split** long-tap format
(`0x2b17` read / `0x2b16` write) with per-bud params 1/2, in-call action in
param 4, and the available action list in param 3.

The action list is reported by the device itself in param 3, e.g. double tap
returns `00 01 02 07`, so the valid action set can be discovered at runtime
instead of hardcoded.

## Not planned features

- Firmware update
