"""Deterministic full host simulation/showcase for OVIS-1.

This module drives the *reference* Python protocol and controller model
through the safety and walking scenarios that matter for a demo:

* boot disarmed even with ARM/FIRE held and no valid link;
* physical ARM off->on cycle with a fresh heartbeat;
* rejection of network commands carrying forbidden arm/fire keys (top-level
  and nested), with no change to armed/shot state;
* wing-open -> 450 ms wing settle -> carriage deploy-out -> 450 ms deploy
  settle interlock; FIRE is ignored before both settle, and close/disarm/
  heartbeat/E-stop stows the carriage before closing the wings;
* physical FIRE press -> one spin-up -> feed-pulse -> retract/coast launch
  sequence with counter-rotating flywheels, hold does not repeat;
* manual-only forward and turn-left walking steps, with aim updates accepted
  while the legs are moving;
* heartbeat loss in mid-swing -> settle on the belly disc + disarm, recovery
  only after fresh heartbeat + ARM cycle + explicit recovery request;
* E-stop in mid-step -> latch ESTOP/settle, ARM cycle and manual recovery;
* a synthetic-person tracking + scripted physical-fire run via ``ovis.sim``.

It is a **host simulation only**: it does not compile/flash the ESP32 firmware
and does not prove any real servo, sensor, radio, camera, current, thermal or
mechanical behaviour.  Run with::

    python3 -m ovis.showcase
    python3 -m ovis.showcase --json-out ../docs/simulation_report.json \
        --markdown-out ../docs/SIMULATION.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Iterable

from . import protocol, sim
from .controller_model import (
    DEPLOY_SETTLE_MS,
    FEED_PULSE_MS,
    FIRE_DEBOUNCE_MS,
    FLYWHEEL_COAST_MS,
    FLYWHEEL_SPINUP_MS,
    HEARTBEAT_TIMEOUT_MS,
    LAUNCH_TOTAL_MS,
    WALK_DISC_MS,
    WALK_HIP_DEG,
    WALK_HIP_MOVE_MS,
    WALK_STAGGER_MS,
    WALK_TURN_DEG,
    WING_OPEN_SETTLE_MS,
    ControllerOutput,
)

DEFAULT_TOKEN = "0123456789abcdef"
REPORT_SCHEMA = "ovis-showcase-v1"
WALK_PHASE_ORDER = ["disc_down", "swing_air", "disc_up", "push", "idle"]
RECOVERY_PHASE_ORDER = ["recover_home", "recover_up", "idle"]


class _Rig:
    """One fake robot link plus a tiny deterministic scenario clock."""

    def __init__(self, token: str, *, mode: str = "manual"):
        self.token = protocol.validate_token(token)
        self.link = sim.FakeRobotLink(self.token)
        self.now_ms = 0
        self.seq = 0
        self.arm = False
        self.fire = False
        self.estop = False
        self.mode = mode
        self.pan = 0.0
        self.tilt = 0.0
        self.flaps = "closed"
        self.ticks = 0
        self.accepted_commands = 0
        self.rejected_commands = 0
        self.telemetry_parsed = 0
        self.telemetry_errors = 0
        self.events: list[dict[str, Any]] = []
        self._prev_state: str | None = None
        self._prev_walk_state: str | None = None
        self.last_out: ControllerOutput | None = None
        self.last_telemetry: dict[str, Any] | None = None

    def _observe(self, out: ControllerOutput) -> None:
        self.last_out = out
        self.link.last_output = out
        telemetry_bytes = self.link.build_telemetry(self.now_ms, out)
        try:
            telemetry = protocol.parse_telemetry(telemetry_bytes)
        except protocol.TelemetryError:
            self.telemetry_errors += 1
        else:
            self.telemetry_parsed += 1
            self.last_telemetry = telemetry
        if self._prev_state != out.state:
            self.events.append(
                {
                    "t_ms": self.now_ms,
                    "event": "state",
                    "from": self._prev_state,
                    "to": out.state,
                }
            )
            self._prev_state = out.state
        if self._prev_walk_state != out.walk_state:
            self.events.append(
                {
                    "t_ms": self.now_ms,
                    "event": "walk_state",
                    "to": out.walk_state,
                    "disc_down": out.walk_disc_down,
                    "steps": out.walk_step_count,
                }
            )
            self._prev_walk_state = out.walk_state

    def tick(
        self,
        dt_ms: int = 0,
        *,
        hb: bool = True,
        walk: str = "none",
        arm: bool | None = None,
        fire: bool | None = None,
        estop: bool | None = None,
        pan: float | None = None,
        tilt: float | None = None,
        flaps: str | None = None,
        mode: str | None = None,
    ) -> ControllerOutput:
        """Advance time and either send a framed command or drop the link.

        With ``hb=True`` a real ``OVIS1|crc32|json`` command datagram is sent
        through ``FakeRobotLink.receive_command`` (sequence/token validated).
        With ``hb=False`` no datagram is sent, modelling heartbeat loss; the
        controller is still ticked with physical inputs so safety behaviour
        can be observed.
        """
        if dt_ms < 0:
            raise ValueError("dt_ms must be >= 0")
        self.now_ms += int(dt_ms)
        if arm is not None:
            self.arm = bool(arm)
        if fire is not None:
            self.fire = bool(fire)
        if estop is not None:
            self.estop = bool(estop)
        if pan is not None:
            self.pan = float(pan)
        if tilt is not None:
            self.tilt = float(tilt)
        if flaps is not None:
            self.flaps = str(flaps)
        if mode is not None:
            self.mode = str(mode)

        self.link.physical_arm = self.arm
        self.link.physical_fire = self.fire
        self.link.estop_pressed = self.estop
        self.ticks += 1
        if hb:
            datagram = protocol.build_command(
                self.seq,
                self.token,
                self.mode,
                pan=self.pan,
                tilt=self.tilt,
                flaps=self.flaps,
                hb=True,
                walk=walk,
            )
            self.seq = protocol.next_seq(self.seq)
            out = self.link.receive_command(datagram, self.now_ms)
            self.accepted_commands += 1
        else:
            out = self.link.controller.tick(
                self.now_ms,
                arm_switch=self.arm,
                fire_raw=self.fire,
                estop_pressed=self.estop,
            )
            self.link.last_output = out
        self._observe(out)
        return out

    def forbidden_probe(self, payload: dict[str, Any]) -> str | None:
        """Send one malicious frame; return exception text if rejected."""
        raw = dict(payload)
        raw.setdefault("v", protocol.PROTOCOL_VERSION)
        raw.setdefault("seq", self.seq)
        raw.setdefault("token", self.token)
        raw.setdefault("mode", self.mode)
        raw.setdefault("pan", self.pan)
        raw.setdefault("tilt", self.tilt)
        raw.setdefault("flaps", self.flaps)
        raw.setdefault("hb", True)
        datagram = protocol.encode_frame(protocol.compact_json(raw))
        try:
            self.link.receive_command(datagram, self.now_ms)
        except protocol.ForbiddenKeyError as exc:
            self.rejected_commands += 1
            return str(exc)
        return None


def _walk_phases(
    rig: _Rig,
    direction: str,
    *,
    steps_before: int,
    aim_update: tuple[float, float] | None = None,
    max_ms: int = 4000,
) -> tuple[ControllerOutput, dict[str, Any]]:
    """Request one edge-triggered walk step and collect its phase trace."""
    phases: list[dict[str, Any]] = []
    moving_hips: set[str] = set()
    aim_applied = False
    aim_applied_ms: int | None = None

    def note(out: ControllerOutput, start_ms: int) -> None:
        nonlocal aim_applied, aim_applied_ms
        if out.walk_moving_hips:
            moving_hips.update(out.walk_moving_hips)
        if not phases or phases[-1]["state"] != out.walk_state:
            phases.append(
                {
                    "state": out.walk_state,
                    "start_ms": rig.now_ms,
                    "t_rel_ms": rig.now_ms - start_ms,
                    "disc_down": out.walk_disc_down,
                    "steps": out.walk_step_count,
                }
            )
        if (
            aim_update is not None
            and not aim_applied
            and out.pan_target == aim_update[0]
            and out.tilt_target == aim_update[1]
        ):
            aim_applied = True
            aim_applied_ms = rig.now_ms

    out = rig.tick(10, walk=direction)
    start_ms = rig.now_ms
    note(out, start_ms)
    out = rig.tick(10, walk="none")
    note(out, start_ms)

    while rig.now_ms - start_ms <= max_ms:
        kwargs: dict[str, Any] = {}
        if (
            aim_update is not None
            and not aim_applied
            and out.walk_state == "swing_air"
        ):
            kwargs.update(pan=aim_update[0], tilt=aim_update[1], flaps="open")
        out = rig.tick(10, walk="none", **kwargs)
        note(out, start_ms)
        if out.walk_state == "idle" and out.walk_step_count == steps_before + 1:
            break
    else:
        raise AssertionError(
            f"walk step {direction!r} did not complete within {max_ms} ms"
        )

    for index, phase in enumerate(phases):
        if index + 1 < len(phases):
            phase["duration_ms"] = phases[index + 1]["start_ms"] - phase["start_ms"]
        else:
            phase["duration_ms"] = 0
        phase["t_rel_ms"] = phase["start_ms"] - start_ms
        del phase["start_ms"]

    cycle_ms = rig.now_ms - start_ms
    return out, {
        "direction": direction,
        "phase_order": [phase["state"] for phase in phases],
        "phases": phases,
        "cycle_ms": cycle_ms,
        "moving_hips_seen": sorted(moving_hips),
        "steps_before": steps_before,
        "steps_after": out.walk_step_count,
        "aim_applied_during_walk": aim_applied,
        "aim_update": list(aim_update) if aim_update is not None else None,
        "aim_applied_rel_ms": (
            aim_applied_ms - start_ms if aim_applied_ms is not None else None
        ),
    }


def _recovery_trace(
    rig: _Rig,
    *,
    steps_expected: int,
    max_ms: int = 3000,
) -> tuple[ControllerOutput, dict[str, Any]]:
    """Request recovery from settled and wait for idle without new step."""
    start_ms = rig.now_ms
    phases: list[dict[str, Any]] = []
    out = rig.tick(10, walk="forward")
    if not phases or phases[-1]["state"] != out.walk_state:
        phases.append({"state": out.walk_state, "t_rel_ms": rig.now_ms - start_ms})
    out = rig.tick(10, walk="none")
    while rig.now_ms - start_ms <= max_ms:
        if out.walk_state == "idle" and rig.now_ms > start_ms:
            # The idle transition may have happened on the previous tick.
            if phases and phases[-1]["state"] == "recover_home":
                phases.append({"state": "idle", "t_rel_ms": rig.now_ms - start_ms})
            break
        out = rig.tick(10, walk="none")
        if not phases or phases[-1]["state"] != out.walk_state:
            phases.append({"state": out.walk_state, "t_rel_ms": rig.now_ms - start_ms})
    else:
        raise AssertionError(f"walk recovery did not finish within {max_ms} ms")
    return out, {
        "phase_order": [phase["state"] for phase in phases],
        "phases": phases,
        "cycle_ms": rig.now_ms - start_ms,
        "steps_before": steps_expected,
        "steps_after": out.walk_step_count,
        "disc_down_final": out.walk_disc_down,
    }


def run_showcase(
    *,
    token: str = DEFAULT_TOKEN,
    tracking_seconds: float = 5.0,
    include_tracking: bool = True,
) -> dict[str, Any]:
    """Run all deterministic host simulation scenarios and return a report."""
    if not isinstance(tracking_seconds, bool) and (
        not isinstance(tracking_seconds, (int, float))
        or not (tracking_seconds > 0)
    ):
        raise ValueError("tracking_seconds must be positive")
    tracking_seconds = float(tracking_seconds)
    rig = _Rig(token)
    checks: list[dict[str, Any]] = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(ok), "detail": detail})

    # 1. Boot: high ARM + held FIRE with no heartbeat must stay disarmed.
    out = rig.tick(0, hb=False, arm=True, fire=True, estop=False)
    boot = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "flywheel_on": out.flywheel_on,
        "feed_active": out.feed_active,
        "launch_phase": out.launch_phase,
        "shots_fired": out.shots_fired,
        "link_fresh": out.link_fresh,
        "heartbeat_fault": out.heartbeat_fault,
        "freeze_aim": out.freeze_aim,
    }
    check(
        "boot_disarmed_with_arm_fire_held_no_link",
        (
            out.state == "DISARMED"
            and not out.armed
            and not out.flywheel_on
            and not out.feed_active
            and out.launch_phase == "idle"
            and out.shots_fired == 0
            and not out.link_fresh
            and out.heartbeat_fault
            and out.freeze_aim
        ),
        "high ARM + held FIRE at boot with no heartbeat stays DISARMED, launcher idle and frozen",
    )

    # 2. Fresh heartbeat, ARM low then ARM rising -> ARMED.
    out = rig.tick(100, hb=True, arm=False, fire=False)
    out = rig.tick(50, hb=True, arm=True)
    arm_cycle = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "link_fresh": out.link_fresh,
        "mode": out.mode,
    }
    check(
        "arm_requires_fresh_link_off_on_cycle",
        out.armed and out.state == "ARMED" and out.link_fresh,
        "ARM off->on with fresh heartbeat reaches ARMED; boot-high was not an edge",
    )

    # 3. Network guard: forbidden arm/fire keys rejected at top level and nested.
    before_guard = (
        rig.last_out.state,
        rig.last_out.armed,
        rig.last_out.shots_fired,
    )
    top_error = rig.forbidden_probe({"fire": True})
    nested_error = rig.forbidden_probe({"pan": {"inner": {"trigger": True}}})
    # A rejected frame must not consume seq or change state; next valid tick works.
    out = rig.tick(10)
    after_guard = (out.state, out.armed, out.shots_fired)
    network_guard = {
        "t_ms": rig.now_ms,
        "top_level_error": top_error,
        "nested_error": nested_error,
        "rejected_commands": rig.rejected_commands,
        "receiver_rejected": rig.link.receiver.rejected,
        "state_before": list(before_guard),
        "state_after": list(after_guard),
        "next_valid_command_accepted": out.link_fresh,
    }
    check(
        "network_forbidden_keys_rejected_no_state_change",
        (
            top_error is not None
            and nested_error is not None
            and rig.rejected_commands == 2
            and rig.link.receiver.rejected == 2
            and before_guard == after_guard
            and out.state == "ARMED"
            and out.armed
        ),
        "top-level fire and nested trigger frames raise ForbiddenKeyError; seq/state unchanged",
    )

    # 4. Wing -> carriage deploy interlock.  Open wings, verify FIRE is blocked
    #    during wing settle and during deploy settle, then let it settle out.
    shots_before_deploy = rig.last_out.shots_fired
    out = rig.tick(10, flaps="open")
    wing_cmd_ms = rig.now_ms
    wing_open_seen = {
        "t_ms": wing_cmd_ms,
        "flaps_open": out.flaps_open,
        "deploy_out": out.deploy_out,
        "deploy_settled": out.deploy_settled,
    }
    # FIRE pressed while wings are still opening: debounced edge ignored.
    rig.tick(10, fire=True)
    out = rig.tick(FIRE_DEBOUNCE_MS, fire=True)
    fire_during_wing_settle = {
        "t_ms": rig.now_ms,
        "launch_phase": out.launch_phase,
        "flywheel_on": out.flywheel_on,
        "shots_fired": out.shots_fired,
    }
    rig.tick(10, fire=False)
    rig.tick(FIRE_DEBOUNCE_MS, fire=False)
    # Advance to the wing-open settle boundary: deploy starts, not settled.
    out = rig.tick(
        max(1, wing_cmd_ms + WING_OPEN_SETTLE_MS - rig.now_ms)
    )
    deploy_start_ms = rig.now_ms
    deploy_started = {
        "t_ms": deploy_start_ms,
        "flaps_open": out.flaps_open,
        "deploy_out": out.deploy_out,
        "deploy_settled": out.deploy_settled,
    }
    # FIRE pressed while carriage is deploying: debounced edge ignored.
    rig.tick(10, fire=True)
    out = rig.tick(FIRE_DEBOUNCE_MS, fire=True)
    fire_during_deploy_settle = {
        "t_ms": rig.now_ms,
        "launch_phase": out.launch_phase,
        "flywheel_on": out.flywheel_on,
        "shots_fired": out.shots_fired,
    }
    rig.tick(10, fire=False)
    rig.tick(FIRE_DEBOUNCE_MS, fire=False)
    out = rig.tick(
        max(1, deploy_start_ms + DEPLOY_SETTLE_MS - rig.now_ms)
    )
    deploy_settled = {
        "t_ms": rig.now_ms,
        "flaps_open": out.flaps_open,
        "deploy_out": out.deploy_out,
        "deploy_settled": out.deploy_settled,
        "shots_fired": out.shots_fired,
    }
    deploy_sequence = {
        "wing_open_settle_ms": WING_OPEN_SETTLE_MS,
        "deploy_settle_ms": DEPLOY_SETTLE_MS,
        "wing_command": wing_open_seen,
        "fire_during_wing_settle": fire_during_wing_settle,
        "deploy_started": deploy_started,
        "fire_during_deploy_settle": fire_during_deploy_settle,
        "deploy_settled": deploy_settled,
    }
    check(
        "wings_settle_then_carriage_deploys_and_fire_waits",
        (
            wing_open_seen["flaps_open"]
            and not wing_open_seen["deploy_out"]
            and fire_during_wing_settle["launch_phase"] == "idle"
            and not fire_during_wing_settle["flywheel_on"]
            and fire_during_wing_settle["shots_fired"] == 0
            and deploy_started["flaps_open"]
            and deploy_started["deploy_out"]
            and not deploy_started["deploy_settled"]
            and fire_during_deploy_settle["launch_phase"] == "idle"
            and not fire_during_deploy_settle["flywheel_on"]
            and fire_during_deploy_settle["shots_fired"] == 0
            and deploy_settled["flaps_open"]
            and deploy_settled["deploy_out"]
            and deploy_settled["deploy_settled"]
            and deploy_settled["shots_fired"] == shots_before_deploy == 0
        ),
        "wings open first; FIRE is blocked during wing settle and carriage deploy settle; deploy settles before fire",
    )

    # 5. Physical FIRE: one press starts one latched twin-flywheel launch:
    #    spinup -> feed pulse -> retract/coast -> idle; holding never repeats.
    out = rig.tick(40, fire=True)  # raw press, debounce starts
    debounce_raw = {
        "t_ms": rig.now_ms,
        "launch_phase": out.launch_phase,
        "flywheel_on": out.flywheel_on,
        "feed_active": out.feed_active,
        "shots_fired": out.shots_fired,
    }
    out = rig.tick(FIRE_DEBOUNCE_MS, fire=True)  # t=230: debounced edge
    fire_start_ms = rig.now_ms
    fire_edge = {
        "t_ms": rig.now_ms,
        "launch_phase": out.launch_phase,
        "flywheel_on": out.flywheel_on,
        "feed_active": out.feed_active,
        "launch_remaining_ms": out.launch_remaining_ms,
        "shots_fired": out.shots_fired,
    }
    phase_entries = [{"phase": out.launch_phase, "t_rel_ms": 0, "shots": out.shots_fired}]
    phase_order = [out.launch_phase]
    last_phase = out.launch_phase
    flywheel_always_on_during_launch = bool(out.flywheel_on)
    feed_ever_active = bool(out.feed_active)
    feed_only_during_feed_phase = True
    feed_start_shots = 0 if out.launch_phase != "feed" else out.shots_fired
    for _ in range(200):
        out = rig.tick(10, fire=True)
        active = out.launch_phase != "idle"
        if active and not out.flywheel_on:
            flywheel_always_on_during_launch = False
        if out.feed_active:
            feed_ever_active = True
        if out.feed_active != (out.launch_phase == "feed"):
            feed_only_during_feed_phase = False
        if not active and out.flywheel_on:
            flywheel_always_on_during_launch = False
        if out.launch_phase != last_phase:
            phase_entries.append(
                {
                    "phase": out.launch_phase,
                    "t_rel_ms": rig.now_ms - fire_start_ms,
                    "shots": out.shots_fired,
                }
            )
            phase_order.append(out.launch_phase)
            if out.launch_phase == "feed":
                feed_start_shots = out.shots_fired
            last_phase = out.launch_phase
        if out.launch_phase == "idle" and rig.now_ms > fire_start_ms:
            break
    else:
        raise AssertionError("physical FIRE launch sequence did not finish")
    launch_end_ms = rig.now_ms
    # Keep FIRE held well past completion: no repeat/stacked launch.
    held_idle_samples = []
    for _ in range(30):
        out = rig.tick(10, fire=True)
        held_idle_samples.append(
            {
                "t_ms": rig.now_ms,
                "launch_phase": out.launch_phase,
                "flywheel_on": out.flywheel_on,
                "feed_active": out.feed_active,
                "shots_fired": out.shots_fired,
            }
        )
    # Release FIRE and let the 30 ms debounce settle before walking.
    rig.tick(10, fire=False)
    out = rig.tick(FIRE_DEBOUNCE_MS, fire=False)
    entry_by_phase = {entry["phase"]: entry for entry in phase_entries}
    spinup_ms = (
        entry_by_phase["feed"]["t_rel_ms"] - entry_by_phase["spinup"]["t_rel_ms"]
        if "feed" in entry_by_phase and "spinup" in entry_by_phase
        else 0
    )
    feed_pulse_ms = (
        entry_by_phase["coast"]["t_rel_ms"] - entry_by_phase["feed"]["t_rel_ms"]
        if "coast" in entry_by_phase and "feed" in entry_by_phase
        else 0
    )
    coast_ms = (
        entry_by_phase["idle"]["t_rel_ms"] - entry_by_phase["coast"]["t_rel_ms"]
        if "idle" in entry_by_phase and "coast" in entry_by_phase
        else 0
    )
    total_launch_ms = launch_end_ms - fire_start_ms
    physical_fire = {
        "raw_press_t_ms": debounce_raw["t_ms"],
        "debounced_edge_t_ms": fire_edge["t_ms"],
        "launch_started": fire_edge["flywheel_on"] and fire_edge["launch_phase"] == "spinup",
        "initial_launch_remaining_ms": fire_edge["launch_remaining_ms"],
        "launch_phase_order": phase_order,
        "phase_entries": phase_entries,
        "flywheel_spinup_ms": spinup_ms,
        "feed_pulse_ms": feed_pulse_ms,
        "flywheel_coast_ms": coast_ms,
        "total_launch_ms": total_launch_ms,
        "shots_before_feed_phase": fire_edge["shots_fired"],
        "shots_at_feed_start": feed_start_shots,
        "feed_active_seen": feed_ever_active,
        "feed_active_only_during_feed_phase": feed_only_during_feed_phase,
        "flywheel_on_through_active_sequence": flywheel_always_on_during_launch,
        "held_idle_samples": len(held_idle_samples),
        "shots_after_press": out.shots_fired,
        "hold_did_not_repeat": all(
            sample["launch_phase"] == "idle"
            and not sample["flywheel_on"]
            and not sample["feed_active"]
            and sample["shots_fired"] == 1
            for sample in held_idle_samples
        ),
        "fire_released_t_ms": rig.now_ms,
    }
    check(
        "physical_fire_one_press_one_flywheel_launch_sequence",
        (
            not debounce_raw["flywheel_on"]
            and not debounce_raw["feed_active"]
            and debounce_raw["shots_fired"] == 0
            and fire_edge["launch_phase"] == "spinup"
            and fire_edge["flywheel_on"]
            and not fire_edge["feed_active"]
            and fire_edge["launch_remaining_ms"] == LAUNCH_TOTAL_MS
            and fire_edge["shots_fired"] == 0
            and phase_order == ["spinup", "feed", "coast", "idle"]
            and spinup_ms == FLYWHEEL_SPINUP_MS
            and feed_pulse_ms == FEED_PULSE_MS
            and coast_ms == FLYWHEEL_COAST_MS
            and total_launch_ms == LAUNCH_TOTAL_MS
            and fire_edge["shots_fired"] == 0
            and feed_start_shots == 1
            and feed_ever_active
            and feed_only_during_feed_phase
            and flywheel_always_on_during_launch
            and physical_fire["hold_did_not_repeat"]
            and out.shots_fired == 1
        ),
        "debounced physical press runs exactly one 350 ms spinup -> 250 ms feed pulse -> 150 ms retract/coast; one shot; hold does not repeat",
    )

    # 6. Forward walking step with pan/tilt update accepted mid-walk.
    out, forward = _walk_phases(
        rig,
        "forward",
        steps_before=0,
        aim_update=(15.0, 5.0),
    )
    forward["pan_after"] = out.pan_target
    forward["tilt_after"] = out.tilt_target
    forward["flaps_after"] = "open" if out.flaps_open else "closed"
    check(
        "forward_step_phases_and_cycle",
        (
            forward["phase_order"] == WALK_PHASE_ORDER
            and forward["cycle_ms"] == 1400
            and forward["steps_after"] == 1
            and forward["moving_hips_seen"] == ["front_left", "front_right"]
        ),
        "disc_down -> swing_air -> disc_up -> push -> idle in 1400 ms; 2 front hips staggered",
    )
    check(
        "aim_update_accepted_during_manual_walk",
        (
            forward["aim_applied_during_walk"]
            and out.pan_target == 15.0
            and out.tilt_target == 5.0
            and out.flaps_open
        ),
        "pan=15/tilt=5/flaps=open applied while walking; legs are not paused",
    )

    # 7. Turn-left step: all three hips, 1600 ms reference cycle.
    out, turn_left = _walk_phases(rig, "turn_left", steps_before=1)
    turn_left["pan_after"] = out.pan_target
    turn_left["tilt_after"] = out.tilt_target
    check(
        "turn_left_step_phases_and_cycle",
        (
            turn_left["phase_order"] == WALK_PHASE_ORDER
            and turn_left["cycle_ms"] == 1600
            and turn_left["steps_after"] == 2
            and turn_left["moving_hips_seen"]
            == ["front_left", "front_right", "rear"]
        ),
        "all three hips at +35 deg, staggered 0/100/200 ms; 1600 ms reference cycle",
    )

    # 8. Heartbeat loss mid-swing -> settle on disc, disarm, require recovery.
    rig.tick(10, walk="back")
    out = rig.tick(10, walk="none")
    for _ in range(100):
        if out.walk_state == "swing_air":
            break
        out = rig.tick(10, walk="none")
    else:
        raise AssertionError("back step did not reach swing_air")
    mid_swing = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "walk_state": out.walk_state,
        "walk_kind": out.walk_kind,
        "walk_disc_down": out.walk_disc_down,
        "steps": out.walk_step_count,
        "hip_targets": {hip: deg for hip, deg in out.walk_hip_targets},
    }
    out = rig.tick(350, hb=False)
    link_loss = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "link_fresh": out.link_fresh,
        "heartbeat_fault": out.heartbeat_fault,
        "freeze_aim": out.freeze_aim,
        "walk_state": out.walk_state,
        "walk_disc_down": out.walk_disc_down,
        "walk_moving_hips": list(out.walk_moving_hips),
        "hip_targets": {hip: deg for hip, deg in out.walk_hip_targets},
        "steps": out.walk_step_count,
        "flywheel_on": out.flywheel_on,
        "feed_active": out.feed_active,
        "launch_phase": out.launch_phase,
    }
    check(
        "heartbeat_loss_mid_step_settles_on_disc",
        (
            mid_swing["walk_state"] == "swing_air"
            and mid_swing["walk_disc_down"]
            and link_loss["walk_state"] == "settled"
            and link_loss["walk_disc_down"]
            and link_loss["walk_moving_hips"] == []
            and not link_loss["armed"]
            and link_loss["heartbeat_fault"]
            and link_loss["freeze_aim"]
            and link_loss["steps"] == mid_swing["steps"] == 2
            and not link_loss["flywheel_on"]
            and not link_loss["feed_active"]
            and link_loss["launch_phase"] == "idle"
        ),
        "heartbeat loss (>300 ms) in swing_air freezes hips, holds disc down, disarms",
    )
    # Heartbeat returns while ARM is still high and a request arrives: ignored.
    out = rig.tick(10, hb=True, walk="forward")
    after_hb_return = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "link_fresh": out.link_fresh,
        "walk_state": out.walk_state,
        "steps": out.walk_step_count,
    }
    rig.tick(10, hb=True, walk="none")
    check(
        "heartbeat_return_does_not_auto_rearm_or_walk",
        (
            after_hb_return["link_fresh"]
            and not after_hb_return["armed"]
            and after_hb_return["state"] == "DISARMED"
            and after_hb_return["walk_state"] == "settled"
            and after_hb_return["steps"] == 2
        ),
        "fresh heartbeat alone does not re-arm or consume the stale walking state",
    )
    # ARM off -> on restores armed, still settled; explicit request recovers.
    rig.tick(10, arm=False)
    out = rig.tick(10, arm=True)
    rearmed_after_loss = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "walk_state": out.walk_state,
        "walk_disc_down": out.walk_disc_down,
        "steps": out.walk_step_count,
    }
    out, recovery = _recovery_trace(rig, steps_expected=2)
    check(
        "link_loss_requires_arm_cycle_and_manual_recovery",
        (
            rearmed_after_loss["armed"]
            and rearmed_after_loss["walk_state"] == "settled"
            and recovery["phase_order"] == RECOVERY_PHASE_ORDER
            and recovery["steps_after"] == 2
            and not recovery["disc_down_final"]
            and out.walk_state == "idle"
        ),
        "ARM off->on + fresh heartbeat then explicit request: recover_home -> recover_up -> idle, no new step",
    )
    # A fresh request after recovery walks normally again (step 3).
    out, post_recovery = _walk_phases(rig, "forward", steps_before=2)
    check(
        "fresh_request_after_recovery_walks_one_step",
        (
            post_recovery["phase_order"] == WALK_PHASE_ORDER
            and post_recovery["steps_after"] == 3
            and out.walk_state == "idle"
        ),
        "after recovery a new edge walks exactly one step (partial step was never counted)",
    )

    # 9. E-stop mid-turn -> latch ESTOP/settle; release alone stays disarmed.
    rig.tick(10, walk="turn_right")
    out = rig.tick(10, walk="none")
    for _ in range(100):
        if out.walk_state == "swing_air":
            break
        out = rig.tick(10, walk="none")
    else:
        raise AssertionError("turn_right step did not reach swing_air")
    estop_mid = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "walk_state": out.walk_state,
        "steps": out.walk_step_count,
    }
    out = rig.tick(10, estop=True)
    estop_press = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "estop_pressed": out.estop_pressed,
        "estop_latched": out.estop_latched,
        "walk_state": out.walk_state,
        "walk_disc_down": out.walk_disc_down,
        "walk_moving_hips": list(out.walk_moving_hips),
        "freeze_aim": out.freeze_aim,
        "flywheel_on": out.flywheel_on,
        "feed_active": out.feed_active,
        "launch_phase": out.launch_phase,
        "steps": out.walk_step_count,
    }
    out = rig.tick(10, estop=False)
    estop_released = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "estop_latched": out.estop_latched,
        "walk_state": out.walk_state,
        "steps": out.walk_step_count,
    }
    rig.tick(10, arm=False, estop=False)
    out = rig.tick(10, arm=True, estop=False)
    rearmed_after_estop = {
        "t_ms": rig.now_ms,
        "state": out.state,
        "armed": out.armed,
        "estop_latched": out.estop_latched,
        "walk_state": out.walk_state,
        "steps": out.walk_step_count,
    }
    out, estop_recovery = _recovery_trace(rig, steps_expected=3)
    check(
        "estop_mid_step_latches_settles_and_requires_cycle",
        (
            estop_mid["walk_state"] == "swing_air"
            and estop_press["state"] == "ESTOP"
            and not estop_press["armed"]
            and estop_press["estop_pressed"]
            and estop_press["estop_latched"]
            and estop_press["walk_state"] == "settled"
            and estop_press["walk_disc_down"]
            and estop_press["walk_moving_hips"] == []
            and estop_press["freeze_aim"]
            and not estop_press["flywheel_on"]
            and not estop_press["feed_active"]
            and estop_press["launch_phase"] == "idle"
            and estop_press["steps"] == 3
            and estop_released["state"] == "DISARMED"
            and estop_released["estop_latched"]
            and not estop_released["armed"]
            and rearmed_after_estop["state"] == "ARMED"
            and rearmed_after_estop["armed"]
            and not rearmed_after_estop["estop_latched"]
            and estop_recovery["phase_order"] == RECOVERY_PHASE_ORDER
            and estop_recovery["steps_after"] == 3
            and out.walk_state == "idle"
        ),
        "E-stop latches ESTOP + settles on disc; release alone stays DISARMED until ARM cycle",
    )

    # 10. Existing tracking simulator with synthetic person and scripted pins.
    tracking_summary: dict[str, Any] | None = None
    if include_tracking:
        summary = sim.run_simulation(
            tracking_seconds,
            fps=20.0,
            token=token,
            link="fake",
            tracking_enabled=True,
            physical_arm_fn=lambda t: t >= 400,
            physical_fire_fn=lambda t: 1400 <= t < 2200,
        )
        tracking_summary = summary.to_dict()
        check(
            "tracking_sim_fake_link_end_to_end",
            (
                summary.telemetry_errors == 0
                and summary.rejected_commands == 0
                and summary.commands_sent == summary.frames
                and summary.telemetry_received == summary.frames
                and summary.tracking_states.get("TRACK", 0) > 0
                and (
                    tracking_seconds < 1.5
                    or (summary.shots == 1 and summary.final_state == "ARMED")
                )
            ),
            "synthetic-person tracking -> framed commands -> fake controller telemetry at 20 Hz",
        )

    final = rig.last_out
    check(
        "all_telemetry_frames_parsed",
        rig.telemetry_errors == 0 and rig.telemetry_parsed == rig.ticks,
        f"{rig.telemetry_parsed}/{rig.ticks} scenario ticks produced valid CRC-framed telemetry",
    )
    check(
        "final_scenario_state",
        (
            final is not None
            and final.state == "ARMED"
            and final.armed
            and final.shots_fired == 1
            and final.walk_state == "idle"
            and final.walk_step_count == 3
            and not final.walk_disc_down
        ),
        "final state ARMED/idle after 1 simulated shot and 3 completed steps",
    )

    failed = [item["name"] for item in checks if not item["passed"]]
    report: dict[str, Any] = {
        "schema": REPORT_SCHEMA,
        "title": "OVIS-1 deterministic full host simulation",
        "scope": (
            "Python reference protocol/safety/walking model only; host simulation "
            "with a fake robot link. Not compiled firmware and not physical hardware."
        ),
        "passed": not failed,
        "checks_passed": len(checks) - len(failed),
        "checks_total": len(checks),
        "failed_checks": failed,
        "checks": checks,
        "reference_constants": {
            "heartbeat_timeout_ms": HEARTBEAT_TIMEOUT_MS,
            "fire_debounce_ms": FIRE_DEBOUNCE_MS,
            "flywheel_spinup_ms": FLYWHEEL_SPINUP_MS,
            "feed_pulse_ms": FEED_PULSE_MS,
            "flywheel_coast_ms": FLYWHEEL_COAST_MS,
            "launch_total_ms": LAUNCH_TOTAL_MS,
            "wing_open_settle_ms": WING_OPEN_SETTLE_MS,
            "deploy_settle_ms": DEPLOY_SETTLE_MS,
            "walk_disc_ms": WALK_DISC_MS,
            "walk_hip_move_ms": WALK_HIP_MOVE_MS,
            "walk_stagger_ms": WALK_STAGGER_MS,
            "walk_hip_deg": WALK_HIP_DEG,
            "walk_turn_deg": WALK_TURN_DEG,
        },
        "boot": boot,
        "arm_cycle": arm_cycle,
        "network_guard": network_guard,
        "deploy_sequence": deploy_sequence,
        "physical_fire": physical_fire,
        "walking": {
            "forward": forward,
            "turn_left": turn_left,
            "heartbeat_loss": {
                "mid_swing": mid_swing,
                "after_loss": link_loss,
                "after_heartbeat_return": after_hb_return,
                "rearmed": rearmed_after_loss,
                "recovery": recovery,
                "fresh_step": post_recovery,
            },
            "estop": {
                "mid_step": estop_mid,
                "pressed": estop_press,
                "released": estop_released,
                "rearmed": rearmed_after_estop,
                "recovery": estop_recovery,
            },
            "final": {
                "state": final.state if final else None,
                "armed": final.armed if final else None,
                "shots_fired": final.shots_fired if final else None,
                "walk_state": final.walk_state if final else None,
                "walk_step_count": final.walk_step_count if final else None,
                "pan_target": final.pan_target if final else None,
                "tilt_target": final.tilt_target if final else None,
            },
        },
        "simulation_counters": {
            "ticks": rig.ticks,
            "accepted_commands": rig.accepted_commands,
            "rejected_forbidden_commands": rig.rejected_commands,
            "telemetry_parsed": rig.telemetry_parsed,
            "telemetry_errors": rig.telemetry_errors,
            "simulated_time_ms": rig.now_ms,
            "walk_steps_completed": final.walk_step_count if final else None,
            "shots_fired": final.shots_fired if final else None,
        },
        "events": rig.events,
        "tracking_simulation": tracking_summary,
    }
    return report


def _md_cell(value: Any) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def render_markdown(report: dict[str, Any]) -> str:
    """Render a human-readable Markdown copy of a showcase report."""
    status = "PASS" if report["passed"] else "FAIL"
    lines: list[str] = [
        "# OVIS-1 simulation report",
        "",
        "> **Host simulation only.** Generated by "
        "`PYTHONPATH=software python3 -m ovis.showcase --json-out docs/simulation_report.json "
        "--markdown-out docs/SIMULATION.md`.",
        "> It exercises the Python reference protocol/controller/walking model with a fake "
        "in-process robot link. It does **not** compile/flash the ESP32-S3 firmware and does "
        "**not** prove any physical servo, sensor, radio, camera, safety or walking behaviour.",
        "",
        f"**Result:** `{status}` — **{report['checks_passed']}/{report['checks_total']}** "
        "host simulation checks passed.",
        "",
        "Machine-readable report with the full event trace and raw values: "
        "[`simulation_report.json`](simulation_report.json).",
        "",
        "## Scope",
        "",
        "This showcase drives framed `OVIS1` commands through the fake robot link and checks:",
        "",
        "- boot stays DISARMED with ARM/FIRE held and no valid link;",
        "- physical ARM off→on cycle with fresh heartbeat;",
        "- network commands with forbidden `fire`/`trigger` keys are rejected at top level and "
        "nested, without changing armed/shot state;",
        "- wings open first and settle (450 ms) before the shared carriage deploys (450 ms); "
        "FIRE is ignored until both are settled;",
        "- one physical FIRE press = one flywheel spin-up (350 ms) → feed pusher pulse (250 ms) → "
        "retract/coast (150 ms) sequence; holding does not repeat;",
        "- manual forward and turn-left steps: `disc_down → swing_air → disc_up → push → idle`, "
        "with aim updates accepted while the legs move;",
        "- heartbeat loss (>300 ms) mid-swing settles on the belly disc, disarms and freezes hips; "
        "fresh link + ARM cycle + explicit recovery request required;",
        "- E-stop mid-step latches `ESTOP`, settles on the disc and requires ARM cycle + recovery;",
        "- synthetic-person tracking through `ovis.sim` over the same framed protocol path.",
        "",
        "## Reference constants used by the model",
        "",
        "| Constant | Value |",
        "|---|---:|",
    ]
    for key, value in report["reference_constants"].items():
        lines.append(f"| `{_md_cell(key)}` | {_md_cell(value)} |")
    lines += [
        "",
        "## Scenario checks",
        "",
        "| Check | Result | Detail |",
        "|---|---|---|",
    ]
    for item in report["checks"]:
        result = "PASS" if item["passed"] else "FAIL"
        lines.append(
            f"| `{_md_cell(item['name'])}` | {result} | {_md_cell(item['detail'])} |"
        )

    walk = report["walking"]
    lines += [
        "",
        "## Walking reference scenarios",
        "",
        "| Scenario | Phase order | Cycle (model) | Steps after | Observed moving hips |",
        "|---|---|---:|---:|---|",
    ]
    for label, item in (
        ("forward", walk["forward"]),
        ("turn_left", walk["turn_left"]),
        ("fresh forward after recovery", walk["heartbeat_loss"]["fresh_step"]),
    ):
        lines.append(
            "| {label} | `{phases}` | {cycle} ms | {steps} | {hips} |".format(
                label=label,
                phases=" → ".join(item["phase_order"]),
                cycle=item["cycle_ms"],
                steps=item["steps_after"],
                hips=_md_cell(", ".join(item["moving_hips_seen"]) or "—"),
            )
        )
    lines += [
        "",
        "The forward/turn cycle values are **reference-model timings** (250 ms disc down/up, "
        "350 ms hip move, 100 ms stagger). The real target is ~1–1.5 s per step and is "
        "**unmeasured** on hardware; see [`WALKING.md`](WALKING.md).",
        "",
        "### Fail-safe snapshots",
        "",
        "| Event | State | Armed | Link fresh | Walk state | Disc down | Steps |",
        "|---|---|---|---|---|---|---:|",
    ]
    failure_rows = [
        ("boot (ARM/FIRE held, no link)", report["boot"]),
        ("heartbeat loss mid-swing", walk["heartbeat_loss"]["after_loss"]),
        ("E-stop pressed mid-step", walk["estop"]["pressed"]),
        ("E-stop released without cycle", walk["estop"]["released"]),
    ]
    for label, item in failure_rows:
        armed = item.get("armed")
        link = item.get("link_fresh", "—")
        walk_state = item.get("walk_state", "—")
        disc = item.get("walk_disc_down", "—")
        lines.append(
            f"| {_md_cell(label)} | {_md_cell(item.get('state', '—'))} | "
            f"{_md_cell(armed)} | {_md_cell(link)} | {_md_cell(walk_state)} | "
            f"{_md_cell(disc)} | {_md_cell(item.get('steps', '—'))} |"
        )

    fire = report["physical_fire"]
    lines += [
        "",
        "## Physical FIRE reference result",
        "",
        f"- Raw press at **{fire['raw_press_t_ms']} ms**; debounced edge at "
        f"**{fire['debounced_edge_t_ms']} ms**.",
        f"- Launch phase order: **{' → '.join(fire['launch_phase_order'])}**; "
        f"spin-up **{fire['flywheel_spinup_ms']} ms**, feed pulse **{fire['feed_pulse_ms']} ms**, "
        f"retract/coast **{fire['flywheel_coast_ms']} ms** (total **{fire['total_launch_ms']} ms**; "
        f"initial remaining **{fire['initial_launch_remaining_ms']} ms**).",
        f"- Flywheel motors on through the active sequence: **{fire['flywheel_on_through_active_sequence']}**; "
        f"feed active only during feed phase: **{fire['feed_active_only_during_feed_phase']}**.",
        f"- Shots counted at feed start: **{fire['shots_at_feed_start']}**; shots after press and full hold: "
        f"**{fire['shots_after_press']}**; hold did not repeat: **{fire['hold_did_not_repeat']}**.",
        "",
        "## Network guard reference result",
        "",
        f"- Top-level forbidden key result: `{_md_cell(report['network_guard']['top_level_error'])}`.",
        f"- Nested forbidden key result: `{_md_cell(report['network_guard']['nested_error'])}`.",
        f"- Rejected commands: **{report['network_guard']['rejected_commands']}**; armed/shot state "
        "unchanged; the next valid framed command was still accepted.",
        "",
    ]
    tracking = report.get("tracking_simulation")
    if tracking:
        lines += [
            "## Synthetic tracking simulation",
            "",
            "`ovis.sim` drove a synthetic person source at 20 Hz into the tracking controller and "
            "fake link; physical ARM/FIRE pins were scripted only for this host demo.",
            "",
            "| Metric | Value |",
            "|---|---:|",
            f"| Frames / commands | {tracking['frames']} / {tracking['commands_sent']} |",
            f"| Telemetry received / errors | {tracking['telemetry_received']} / {tracking['telemetry_errors']} |",
            f"| Rejected commands | {tracking['rejected_commands']} |",
            f"| Simulated shots | {tracking['shots']} |",
            f"| Final state | `{tracking['final_state']}` |",
            f"| Final pan / tilt | {tracking['final_pan_deg']}° / {tracking['final_tilt_deg']}° |",
            f"| Tracking state counts | `{json.dumps(tracking['tracking_states'], sort_keys=True)}` |",
            "",
        ]
    counters = report["simulation_counters"]
    lines += [
        "## Scenario counters",
        "",
        f"- Ticks: **{counters['ticks']}**; accepted framed commands: "
        f"**{counters['accepted_commands']}**; rejected forbidden frames: "
        f"**{counters['rejected_forbidden_commands']}**.",
        f"- Telemetry parsed / errors: **{counters['telemetry_parsed']}** / "
        f"**{counters['telemetry_errors']}**.",
        f"- Simulated scenario time: **{counters['simulated_time_ms']} ms**; completed walking "
        f"steps: **{counters['walk_steps_completed']}**; simulated shots: "
        f"**{counters['shots_fired']}**.",
        "",
        "## Reproduce",
        "",
        "```bash",
        "cd software",
        "PYTHONPATH=. python3 -m ovis.showcase",
        "# regenerate both committed artifacts from repo root:",
        "PYTHONPATH=software python3 -m ovis.showcase \\",
        "  --json-out docs/simulation_report.json --markdown-out docs/SIMULATION.md",
        "```",
        "",
        "## What remains unverified",
        "",
        "Firmware compilation/flashing, ESP32 timing, UDP/Wi-Fi/MJPEG behavior, PCA9685/servo "
        "outputs, real motor/flywheel spin-up/RPM/launch, 6 mm BB feed/pusher linkage, E-stop/ARM "
        "hardware cuts, dual-motor current/thermal margins, "
        "camera FOV through the shell slit, printed fits, walking speed/turn/slip, over-centre "
        "hold and the 1.3 kg rough-rig gate are all **UNRUN** here. Track them in "
        "[`OPEN_ISSUES.md`](OPEN_ISSUES.md).",
        "",
    ]
    return "\n".join(lines)


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python3 -m ovis.showcase",
        description="Deterministic full OVIS-1 host simulation (fake robot link; "
        "no real hardware or firmware).",
    )
    parser.add_argument(
        "--json-out",
        default=None,
        help="write the full JSON report to this path",
    )
    parser.add_argument(
        "--markdown-out",
        default=None,
        help="write the Markdown report to this path",
    )
    parser.add_argument(
        "--tracking-seconds",
        type=float,
        default=5.0,
        help="duration of the synthetic tracking sub-simulation (default 5 s)",
    )
    parser.add_argument(
        "--no-tracking",
        action="store_true",
        help="skip the SyntheticPersonSource tracking sub-simulation",
    )
    return parser


def main(argv: Iterable[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        report = run_showcase(
            tracking_seconds=args.tracking_seconds,
            include_tracking=not args.no_tracking,
        )
    except (ValueError, AssertionError, protocol.ProtocolError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if args.json_out:
        path = Path(args.json_out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.markdown_out:
        path = Path(args.markdown_out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_markdown(report), encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
