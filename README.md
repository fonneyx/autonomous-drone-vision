# Autonomous Drone Vision

[![CI](https://github.com/fonneyx/autonomous-drone-vision/actions/workflows/ci.yml/badge.svg)](https://github.com/fonneyx/autonomous-drone-vision/actions/workflows/ci.yml)

A ground station for ArduPilot drones. You pick a person or vehicle on the camera view, and the drone follows it at a
safe distance, avoids obstacles and records the flight. The laptop does the vision and the decisions; the drone only
needs a flight controller, a camera and a radio link.

**Status: early development.** Nothing flies yet. The parts below are what exists today.

## What works now

- **Webcam prototype.** Tracks one person with YOLO11-pose, keeps the lock on that person with re-identification,
  and turns voice commands (Vosk, offline) and hand gestures into simulated drone commands through a command arbiter.
- **Obstacle avoidance in simulation.** A PPO pilot trained in a MuJoCo obstacle course (99 % of runs finished with
  40 obstacles), a classical follow-the-gap pilot to compare against, and a safety shield that can override both.
- **Flight database.** PostgreSQL schema for flights, telemetry and command decisions, with test data and queries
  checked in CI.
- **Command measurements.** Scripts that measure gesture and voice accuracy by distance and noise, and command
  latency.

## Not built yet

Selecting any object to follow, ArduPilot SITL and MAVLink link, depth from the camera, the web dashboard, and flight
on a real drone. The plan is in [docs/architecture.md](docs/architecture.md).

## How it works

ArduPilot flies the drone and keeps it stable. This project runs on a laptop and sends it velocity commands over
MAVLink. Each camera frame passes through four parts:

- **Perception** finds people and vehicles and keeps the lock on the chosen target.
- **Follow controller** works out where the drone should be to keep its distance.
- **Pilot** steers around obstacles: a reinforcement-learning pilot or a classical one.
- **Safety shield** enforces the minimum distance and speed limit, and hovers when the target is lost.

Only the operator, people who agreed to be followed and the operator's own vehicles can be selected as targets.
Everything is written to PostgreSQL for replay and reports; the database is never in the control loop. Details are
in [docs/architecture.md](docs/architecture.md).

## Interface

Design of the web dashboard, not built yet. All screens are in [docs/ui/screens](docs/ui/screens) as PNG and draw.io.

<img src="docs/ui/screens/03-home.png" alt="Live flight screen, wireframe" width="720">

Navigation between screens ([PNG](docs/ui/navigation.png), [draw.io](docs/ui/navigation.drawio)):

<img src="docs/ui/navigation.png" alt="Navigation between screens" width="720">

Requirement IDs refer to [docs/requirements.md](docs/requirements.md).

| Screen | Requirement | Table | Columns |
|---|---|---|---|
| [01 Sign in](docs/ui/screens/01-sign-in.png) | R1 | operator | email |
| [02 Register operator](docs/ui/screens/02-register.png) · [with errors](docs/ui/screens/02-register-errors.png) | R1 | operator | full_name, email, consent_given_at, template_path |
| [03 Home - live flight](docs/ui/screens/03-home.png) · [command ignored](docs/ui/screens/03-home-command-ignored.png) | R4, R5, R6, R7 | flight, telemetry_sample, drone, command_event | flight_id, environment; flight_mode, altitude_m, battery_pct, distance_to_operator_m, recorded_at; name; command, source, decision, reason, created_at |
| [04 Start flight](docs/ui/screens/04-start-flight.png) | R3 | flight, flight_model, drone, ml_model | operator_id, drone_id, environment, started_at; model_id |
| [05 Send command](docs/ui/screens/05-send-command.png) | R4, R5 | command_event | flight_id, command, reason, source, created_at, decision (read-only, set by the arbiter) |
| [06 Command log](docs/ui/screens/06-command-log.png) | R4, R7 | command_event, flight, operator, drone | created_at, source, command, decision, reason; full_name; name |
| [07 Flight reports](docs/ui/screens/07-flight-reports.png) | R8 | flight, flight_model, ml_model, telemetry_sample, command_event | queries Q2 and Q3 in schema.sql |

Five colours are used, on neutral white and light grey backgrounds. Each status keeps its colour on every screen.

| Colour | Hex | Used for |
|---|---|---|
| Green | `#1a7f37` | `command_event.decision = 'accepted'` |
| Red | `#cf222e` | `command_event.decision = 'rejected'`, error and validation messages |
| Blue | `#0969da` | flight in the air (`flight.ended_at IS NULL`), buttons and links |
| Grey | `#8c959f` | flight ended (`flight.ended_at` set), hints, read-only fields |
| Ink | `#1f2328` | text, dark panels on the live video |

Error messages and the interface walkthrough: [docs/ui](docs/ui/README.md#errors), [evaluation](docs/ui/evaluation.md).

## Getting started

Python 3.11 or newer.

```bash
git clone https://github.com/fonneyx/autonomous-drone-vision.git
cd autonomous-drone-vision
python -m venv .venv
.venv\Scripts\activate                    # Linux/macOS: source .venv/bin/activate
pip install -e . --group dev
python scripts/tools/download_models.py  # trained avoidance pilot
```

```bash
python scripts/demo/webcam_followme.py   # webcam prototype
python scripts/demo/fly_avoidance.py     # RL pilot flying the obstacle course
python -m pytest -q                      # tests
```

## Layout

```
src/dronevision/   perception, control, voice, sim, evaluation
configs/           settings
scripts/           demos, training, evaluation, tools, diagram builders
results/           measurement results
docs/              architecture, requirements, diagrams, database, interface design
```

## License

All rights reserved, see [LICENCE](LICENCE). Ultralytics YOLO is AGPL-3.0.
