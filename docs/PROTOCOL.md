# OVIS-1 host wire protocol (legacy source — read the gate)

> **IMPORTANT GATE:** The legacy pre-existing host protocol/controller/
> firmware sources are **legacy and not reconciled** with the stationary CAD
> revision. They still expose `walk` requests, old wing/deploy state names,
> `deploy_out`/`deploy_settled` telemetry and ch9 deploy behavior. The
> stationary CAD has **no mobile base and no ch9 deploy actuator**; PCA9685 ch9
> is reserved/unused. Treat `flaps` as the intended open/close request for the
> new lateral slide shields/pods (ch3/ch4), and do not power legacy firmware
> until the channel map/interlocks are reconciled and bench-verified. See
> [`OPEN_ISSUES.md`](OPEN_ISSUES.md) G3 and `docs/DESIGN.md` §10.
>
> Safety scope: **6 mm plastic airsoft BBs only**; ANSI Z87.1/EN166 eye
> protection, controlled backstop and fixed wheel guards/enclosures are
> mandatory; never aim at people, eyes or pets; no metal/steel/glass BBs or
> other projectiles; **no velocity/Joule claims**.

## 1. Transport and framing

- UDP command port **4210**, telemetry responses sent back to sender port
  **4211** at about 20 Hz.
- Frame bytes: `OVIS1|<crc32hex>|<compact-json>\n`
  - ASCII magic `OVIS1`, then `|`;
  - IEEE CRC32 (zlib) of the exact JSON bytes as 8 lowercase hex digits;
  - compact canonical JSON (`separators=(",",":")`, sorted keys, ASCII,
    NaN/Inf rejected);
  - LF terminator; max frame **1024 bytes**; payload must not contain `|` or
    newline.
- CRC mismatch, bad magic/format, oversized/empty frames, non-object JSON and
  malformed telemetry are rejected.
- Session token: 16 lowercase hex chars generated at boot; commands include it
  and the receiver uses constant-time comparison. Sequence number is uint32 and
  must be strictly newer (wrap-aware: duplicate/stale/too-far-behind rejected).

## 2. Command schema (current legacy source)

Command JSON must contain exactly these core fields plus the currently allowed
optional legacy `walk` field:

| Field | Type / range | Meaning |
|---|---|---|
| `v` | integer `1` | Protocol version |
| `seq` | uint32 `0…4294967295` | Strictly increasing sequence |
| `token` | string `^[0-9a-f]{16}$` | Boot session token |
| `mode` | `stow` \| `manual` \| `track` | Controller mode request |
| `pan` | finite number `-80.0…+80.0` | Pan aim degrees (planning ±80°) |
| `tilt` | finite number `-10.0…+20.0` | Tilt aim degrees (planning −10/+20°) |
| `flaps` | `closed` \| `open` | Intended lateral slide shield/pod open/close request (legacy code still treats as old wings+deploy) |
| `hb` | boolean | Fresh heartbeat; link timeout >300 ms drops heartbeat/faults |
| `walk` (optional) | `none` \| `forward` \| `back` \| `turn_left` \| `turn_right` \| `halt` | **Legacy mobility request from pre-rebuild work; no mobile base exists in stationary CAD. Must be removed/disabled during firmware/host reconciliation.** Default `none` |

- **No command may contain `arm`, `fire`, `trigger` or `shoot` keys** (matched
  case-insensitively after trimming, at any nesting depth, including in
  lists). Such commands are rejected without changing armed/shot state.
  Network commands cannot arm or fire; physical ARM and FIRE pins are the only
  arming/firing paths.
- Extra/unknown fields, missing required fields, wrong types, booleans where
  numbers are required, non-finite numbers, wrong token and stale sequence are
  rejected.

## 3. Telemetry and controller behavior (legacy caveat)

Both commands and telemetry use the same CRC-framed JSON envelope; telemetry
is read-only status and may contain `arm`/`estop` keys (the forbidden-key rule
applies to commands only). Current `ControllerOutput` source includes fields:
`now_ms`, `state` (`DISARMED`/`ARMED`/`ESTOP`), `armed`, `flywheel_on`,
`feed_active`, `launch_phase`, `launch_remaining_ms`, `shots_fired`, `mode`,
`pan_target`, `tilt_target`, `flaps_open`, `deploy_out` (legacy),
`deploy_settled` (legacy), `link_fresh`, `heartbeat_fault`, `estop_pressed`,
`estop_latched`, `freeze_aim`, `fire_release_required`, plus legacy mobile
fields `walk_state`, `walk_kind`, `walk_step_count`, `walk_disc_down`,
`walk_hip_targets`, `walk_moving_hips`.

- Boot is DISARMED; ARM already high at boot does not arm. Arming requires an
  observed ARM off→on transition with fresh heartbeat and no E-stop.
- E-stop latches ESTOP, disarms and immediately cuts motors/feed; release does
  not re-arm. Heartbeat loss >300 ms freezes aim, cuts motors/feed, blocks
  arming/firing until fresh heartbeat **and** an ARM off→on cycle.
- Physical FIRE (GPIO42) only: one debounced release→press starts one sequence
  **spin-up 350 ms → feed pulse 250 ms → coast/retract 150 ms**; holding does
  not repeat; too-early presses are ignored. Feed planning pulse is 1500 µs
  rest / 1050 µs push on ch2 (both feed SG90s in parallel). Abort cuts motors
  and returns feed rest at once.
- Legacy controller still gates FIRE on old wing-open settle (450 ms) and
  ch9 carriage-deploy settle (450 ms); this is **not valid** for the stationary
  lateral-slide design and must be replaced by the bench-verified slide/shield
  interlock on ch3/ch4 with no ch9 deploy.

## 4. Reconciliation checklist (not yet done)

1. Decide whether to drop `walk` from core/optional command schema and remove
   legacy `walk_*` telemetry, or reject/ignore it cleanly; update protocol/
   controller/logger/dashboard/sim/showcase/tests and docs.
2. Reinterpret `flaps` (or rename if changing protocol) as left/right slide
   shields open/closed on ch3/ch4; remove ch9 `deploy_*` states/pulses and
   `deploy_out`/`deploy_settled` telemetry; preserve unrelated gel/twin-layout
   work and the pre-existing gel firmware path.
3. Preserve 350/250/150 ms launch timing and 1500/1050 µs feed pulse unless
   bench tests force a documented change; keep E-stop/ARM/heartbeat/FIRE
   safety behavior. Bench-calibrate slide endpoints before enabling powered
   slide motion; never route a servo to ch9.
4. Do not treat host Python simulation (`docs/SIMULATION.md`; the stale
   `docs/simulation_report.json` was removed) as hardware proof or current
   stationary CAD verification. No physical test has been run.
