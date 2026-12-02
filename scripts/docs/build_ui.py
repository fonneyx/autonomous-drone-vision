"""Build the user-interface design: navigation diagram and screen wireframes (draw.io + PNG).

    python scripts/docs/build_ui.py

Writes docs/ui/navigation.{drawio,png} and docs/ui/screens/NN-name.{drawio,png}. Form fields follow the columns of
docs/database/schema.sql, and lists show its INSERT test data. Requirement IDs (R1-R8) are those in docs/requirements.md.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagram_kit import Diagram  # noqa: E402
from wireframe_kit import BLUE, GREY, INK, LINE, PAPER, RED, Screen  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
UI = ROOT / "docs" / "ui"
SCREENS = UI / "screens"
USER = "Aidar Serikov"


# ---------------------------------------------------------------- screens
def sign_in() -> Screen:
    s = Screen("01-sign-in", "Sign in")
    s.rect(290, 150, 380, 300, fill="#ffffff", stroke=LINE, rounded=True)
    s.text(320, 170, 320, 30, "Operator sign-in", 15, bold=True)
    s.field(320, 215, 320, "Email", "operator1@dronevision.local", required=True,
            hint="The email you registered with")
    s.button(320, 310, 320, "Sign in", primary=True)
    s.text(320, 366, 320, 24, "New operator?", 12, color=GREY, align="center")
    s.button(400, 392, 160, "Register")
    return s


def register(errors: bool = False) -> Screen:
    name = "02-register-errors" if errors else "02-register"
    s = Screen(name, "Register operator", back="Sign in")
    s.text(24, 116, 900, 24, "Fields are stored in the operator table. * = required.", 12, color=GREY)
    if errors:
        s.field(24, 150, 440, "Full name", "", required=True,
                error="Enter your full name, for example: Aidar Serikov.")
        s.field(24, 240, 440, "Email", "aidar.serikov@mail", required=True,
                error="Email format is wrong. Example: name@mail.com")
    else:
        s.field(24, 150, 440, "Full name", "Aidar Serikov", required=True, hint="Up to 100 characters")
        s.field(24, 240, 440, "Email", "operator1@dronevision.local", required=True,
                hint="Used to sign in; must be unique")
    s.text(24, 330, 440, 20, "Consent *", 12, bold=True)
    s.checkbox(24, 352, "I agree that my appearance is stored so the drone recognises only me.",
               checked=not errors,
               error="Tick the box to continue: without consent the drone cannot recognise you." if errors else "")
    s.field(24, 410, 440, "Consent given at", "2026-11-20 10:00" if not errors else "set when the box is ticked",
            kind="datetime", readonly=True, hint="Filled in automatically")
    # appearance template (optional)
    s.text(520, 150, 400, 20, "Appearance template", 12, bold=True)
    s.image(520, 172, 400, 210, "Camera preview")
    s.button(520, 392, 190, "Capture from camera")
    s.text(720, 392, 220, 36, "templates/operator_1.npz" if not errors else "optional", 11, color=GREY)
    s.line(0, 560, 960, 560)
    s.button(24, 580, 140, "Save", primary=True)
    s.button(176, 580, 120, "Cancel")
    s.text(312, 580, 600, 36, "After saving you return to Sign in. Sign in with this email.", 12, color=GREY)
    return s


def _panel(s: Screen, x, y, w, h) -> None:
    s.rect(x, y, w, h, fill=INK, stroke=INK, rounded=True)


def _scale(s: Screen, x, label: str, value: float, top: float, shown: str, ticks: list[str]) -> None:
    """Vertical HUD scale: ticks from bottom (0) to top, and a marker box at the current value."""
    _panel(s, x, 146, 112, 200)
    s.text(x, 150, 112, 22, label, 11, bold=True, color=LINE, align="center")
    y0, span = 328, 144
    s.line(x + 38, y0, x + 38, y0 - span, color=GREY)
    for i, tick in enumerate(ticks):
        ty = y0 - span * i / (len(ticks) - 1)
        s.line(x + 33, ty, x + 43, ty, color=GREY)
        s.text(x + 4, ty - 9, 28, 18, tick, 10, color=LINE, align="right")
    vy = y0 - span * value / top
    s.rect(x + 46, vy - 12, 62, 24, fill="#ffffff", stroke="#ffffff")
    s.text(x + 46, vy - 12, 62, 24, shown, 12, bold=True, align="center")


def _person(s: Screen, x, y, w, h) -> None:
    """Simple figure inside a tracking box drawn as four corner brackets."""
    s.rect(x + w / 2 - 12, y + 18, 24, 26, fill=INK, stroke=INK, rounded=True)
    s.rect(x + w / 2 - 22, y + 48, 44, 60, fill=INK, stroke=INK, rounded=True)
    s.rect(x + w / 2 - 18, y + 104, 14, h - 116, fill=INK, stroke=INK)
    s.rect(x + w / 2 + 4, y + 104, 14, h - 116, fill=INK, stroke=INK)
    for cx, dx in ((x, 22), (x + w, -22)):
        for cy, dy in ((y, 22), (y + h, -22)):
            s.line(cx, cy, cx + dx, cy, color="#ffffff", lw=2.5)
            s.line(cx, cy, cx, cy + dy, color="#ffffff", lw=2.5)


def home(ignored: bool = False) -> Screen:
    """Live flight as a head-up display: video fills the screen, values sit on dark panels."""
    s = Screen("03-home-command-ignored" if ignored else "03-home", "", user=USER)
    if ignored:  # flight 3: its telemetry_sample and command_event 8
        flight, mode, altitude, battery = "Flight 3  -  MuJoCo quad  -  sim", "BRAKE", 1.80, 60
        updated, track = "2026-11-24 10:19:00", "LOST"
        last = ("stop  -  gesture  -  10:14:00", "hand belongs to another person", "rejected")
    else:  # flight 1: telemetry_sample 2 and command_event 2
        flight, mode, altitude, battery = "Flight 1  -  SITL copter  -  sim", "GUIDED", 2.40, 81
        updated, track = "2026-11-23 11:06:00", "LOCKED"
        last = ("go_higher  -  voice  -  11:05:00", "voice command from operator", "accepted")
    # video placeholder: sky and ground
    s.rect(0, 48, 960, 220, fill=LINE, stroke=LINE)
    s.rect(0, 268, 960, 292, fill=GREY, stroke=GREY)
    # header panels
    _panel(s, 16, 62, 400, 66)
    s.text(28, 66, 200, 30, "Live flight", 17, bold=True, color="#ffffff")
    s.text(28, 96, 370, 24, flight, 12, color=LINE)
    s.chip(314, 70, "in flight", w=90, solid=True)
    _panel(s, 728, 62, 216, 66)
    s.text(740, 66, 196, 26, "Updated", 11, color=LINE)
    s.text(740, 94, 196, 26, updated, 12.5, bold=True, color="#ffffff")
    # side scales
    _scale(s, 16, "ALTITUDE", altitude, 5, f"{altitude:.2f} m", ["0", "1", "2", "3", "4", "5"])
    _scale(s, 832, "BATTERY", battery, 100, f"{battery} %", ["0", "25", "50", "75", "100"])
    # target
    if ignored:
        _panel(s, 366, 164, 228, 66)
        s.text(378, 168, 204, 28, "Operator not in view", 13, bold=True, color="#ffffff")
        s.text(378, 196, 204, 26, f"Searching for {USER}", 11.5, color=LINE)
        s.banner(150, 344, 660, 112, "Command ignored: the hand belongs to another person.",
                 f"Only {USER} can command this drone. Face the camera alone and hold\n"
                 "the sign again (open palm = stop, 1.0 s), or press STOP or LAND below.")
        s.button(696, 352, 100, "Dismiss", color=INK)
        s.button(696, 408, 100, "Open log", primary=True)
    else:
        _person(s, 410, 170, 130, 220)
        _panel(s, 560, 182, 190, 80)
        s.text(572, 186, 170, 22, "OPERATOR", 11, bold=True, color=LINE)
        s.text(572, 208, 170, 24, USER, 13, bold=True, color="#ffffff")
        s.text(572, 232, 170, 24, "Distance  4.05 m", 12, color="#ffffff")
    # status strip
    _panel(s, 16, 474, 928, 74)
    for x, label, value in ((36, "FLIGHT MODE", mode), (206, "TRACK", track)):
        s.text(x, 480, 150, 22, label, 11, color=LINE)
        s.text(x, 504, 150, 32, value, 17, bold=True, color="#ffffff")
    s.text(376, 480, 200, 22, "LAST COMMAND", 11, color=LINE)
    s.text(376, 500, 400, 24, last[0], 13, bold=True, color="#ffffff")
    s.text(376, 522, 400, 22, last[1], 11.5, color=LINE)
    s.chip(830, 500, last[2], w=96, solid=True)
    # actions
    s.rect(0, 560, 960, 80, fill=PAPER, stroke=GREY)
    s.button(24, 582, 110, "STOP", primary=True)
    s.button(146, 582, 140, "LAND (confirm)", primary=True)
    s.button(298, 582, 150, "More commands")
    s.button(490, 582, 130, "Start flight")
    s.button(632, 582, 140, "Command log")
    s.button(784, 582, 150, "Flight reports")
    return s


def start_flight() -> Screen:
    s = Screen("04-start-flight", "Start flight", user=USER, back="Home")
    s.text(24, 116, 900, 24, "Creates a row in the flight table and links the selected models (flight_model).", 12,
           color=GREY)
    s.field(24, 150, 420, "Operator", USER, readonly=True, hint="The signed-in operator")
    s.field(24, 240, 420, "Drone", "SITL copter  (SIM-001)", kind="select", required=True)
    s.field(24, 330, 420, "Environment", "sim", kind="select", required=True, hint="sim or real")
    s.field(24, 420, 420, "Start time", "2026-11-23 11:00", kind="datetime", required=True,
            hint="Now by default")
    # open drone list to show the choices from the drone table
    s.rect(500, 150, 436, 150, fill="#ffffff", stroke=LINE, rounded=True)
    s.text(516, 156, 400, 26, "Drone list (from the drone table)", 12, bold=True)
    for i, d in enumerate(["SITL copter  -  ArduPilot SITL quad  -  SIM-001",
                           "MuJoCo quad  -  MuJoCo simulated quad  -  SIM-002",
                           "Falcon F450  -  F450 quadcopter  -  KZ-UAV-0450"]):
        s.text(516, 186 + i * 34, 410, 30, d, 11.5)
    s.text(500, 320, 436, 20, "Models used in this flight", 12, bold=True)
    for i, (m, on) in enumerate([("yolo11s-pose  (person_pose 11.0)", True),
                                 ("gesture_recognizer  (gesture 0.10.30)", True),
                                 ("vosk-small-en  (voice 0.15)", True), ("ppo-avoidance  (avoidance 2)", False)]):
        s.checkbox(500, 346 + i * 30, m, checked=on)
    s.line(0, 560, 960, 560)
    s.button(24, 580, 160, "Start flight", primary=True)
    s.button(196, 580, 120, "Cancel")
    return s


def send_command() -> Screen:
    s = Screen("05-send-command", "Send command", user="Timur Akhmetov", back="Home")  # command_event 9
    s.text(24, 116, 900, 24, "The dashboard path of the landing scenario: the command goes straight to the "
           "arbiter. The database only records it.", 12, color=GREY)
    s.field(24, 150, 420, "Flight", "Flight 4  -  Falcon F450  -  real", kind="select", required=True,
            hint="Flights of the signed-in operator")
    s.field(24, 240, 420, "Command", "land", kind="select", required=True,
            hint="land, stop, come_back, follow_me, go_higher, take_photo")
    s.field(24, 330, 420, "Reason", "dashboard button", required=True, hint="Up to 80 characters")
    s.field(24, 420, 200, "Source", "dashboard", readonly=True)
    s.field(244, 420, 200, "Time", "2026-11-24 17:03:30", kind="datetime", readonly=True)
    s.field(24, 490, 420, "Decision", "accepted or rejected, set by the arbiter", readonly=True)
    s.rect(500, 150, 436, 170, fill=PAPER, stroke=LINE, rounded=True)
    s.text(516, 160, 400, 26, "What happens next", 12.5, bold=True)
    s.text(516, 192, 410, 110,
           "1. The arbiter checks priority and flight mode.\n2. If accepted, LAND is sent to ArduPilot over MAVLink\n"
           "    and the status on Home changes to Landing.\n3. If rejected, Home shows the reason.\n"
           "4. The decision is recorded in command_event.\n    The drone does not wait for the database.", 12)
    s.line(0, 560, 960, 560)
    s.button(24, 580, 160, "Send LAND", primary=True)
    s.button(196, 580, 120, "Cancel")
    s.text(332, 580, 600, 36, "Not sent yet: press Send LAND to confirm. Until then the drone keeps flying.", 12)
    return s


COMMANDS = [  # command_event INSERT rows joined as in query Q1
    ("2026-11-23 11:03:10", "Aidar Serikov", "SITL copter", "gesture", "stop", "accepted", "operator gesture, held 1.0 s"),
    ("2026-11-23 11:05:00", "Aidar Serikov", "SITL copter", "voice", "go_higher", "accepted", "voice command from operator"),
    ("2026-11-23 11:11:30", "Aidar Serikov", "SITL copter", "gesture", "land", "accepted", "operator gesture, held 1.5 s"),
    ("2026-11-23 15:31:00", "Aruzhan Sadykova", "SITL copter", "voice", "follow_me", "accepted", "voice command from operator"),
    ("2026-11-23 15:36:20", "Aruzhan Sadykova", "SITL copter", "voice", "take_photo", "rejected", "confidence below 0.60"),
    ("2026-11-23 15:40:10", "Aruzhan Sadykova", "SITL copter", "voice", "land", "accepted", "voice command from operator"),
    ("2026-11-24 10:10:00", "Aidar Serikov", "MuJoCo quad", "gesture", "come_back", "accepted", "wave detected (3 swings)"),
    ("2026-11-24 10:14:00", "Aidar Serikov", "MuJoCo quad", "gesture", "stop", "rejected", "hand belongs to another person"),
    ("2026-11-24 17:03:30", "Timur Akhmetov", "Falcon F450", "dashboard", "land", "accepted", "dashboard button"),
]


def command_log() -> Screen:
    s = Screen("06-command-log", "Command log", user=USER, back="Home")
    s.field(24, 116, 180, "Decision", "All", kind="select")
    s.field(220, 116, 180, "Source", "All", kind="select")
    s.text(420, 138, 500, 34, "9 commands  -  7 accepted, 2 rejected", 12, color=GREY)
    s.table(24, 196, [("Time", 150), ("Operator", 138), ("Drone", 104), ("Source", 84), ("Command", 92),
                      ("Decision", 100), ("Reason", 244)], [list(r) for r in COMMANDS], row_h=34, chip_col=5)
    return s


def reports() -> Screen:
    s = Screen("07-flight-reports", "Flight reports", user=USER, back="Home")
    s.text(24, 116, 900, 24, "Flights (query Q3)", 13, bold=True)
    flights = [
        ["1", "Aidar Serikov", "sim", "12.0", "gesture_recognizer, vosk-small-en, yolo11s-pose", "67 %", "ended"],
        ["2", "Aruzhan Sadykova", "sim", "11.0", "vosk-small-en, yolo11s-pose", "72 %", "ended"],
        ["3", "Aidar Serikov", "sim", "15.0", "gesture_recognizer, ppo-avoidance, yolo11s-pose", "60 %", "ended"],
        ["4", "Timur Akhmetov", "real", "4.0", "gesture_recognizer, yolo11s-pose", "99 %", "ended"],
    ]
    s.table(24, 144, [("Flight", 64), ("Operator", 140), ("Env.", 60), ("Minutes", 76), ("Models used", 362),
                      ("Min battery", 100), ("Status", 110)], flights, row_h=34, chip_col=6)
    s.text(24, 330, 900, 24, "Commands by source (query Q2)", 13, bold=True)
    s.table(24, 358, [("Source", 140), ("Commands", 110), ("Accepted", 110), ("Accepted %", 120),
                      ("Avg latency, ms", 150)],
            [["voice", "4", "3", "75.0", "660"], ["gesture", "4", "3", "75.0", "1243"],
             ["dashboard", "1", "1", "100.0", "120"]], row_h=34)
    s.line(0, 560, 960, 560)
    s.button(24, 580, 160, "Export CSV", primary=True)
    s.button(196, 580, 120, "Back")
    return s


# ---------------------------------------------------------------- navigation
def navigation() -> Diagram:
    d = Diagram("navigation", 1300, 800, "Navigation between screens (R = requirement ID)")
    box = dict(w=240, h=90)
    d.node("s01", "process", 40, 200, label="01 Sign in", number="R1", **box)
    d.node("s02", "process", 40, 500, label="02 Register operator", number="R1", **box)
    d.node("s03", "process", 520, 60, 240, 630, "03 Home\n(live flight)", number="R4, R5, R6, R7")
    right = [("s04", "04 Start flight", "R3"), ("s05", "05 Send command", "R4, R5"),
             ("s06", "06 Command log", "R4, R7"), ("s07", "07 Flight reports", "R8")]
    for i, (sid, label, req) in enumerate(right):
        d.node(sid, "process", 1000, 60 + i * 180, label=label, number=req, **box)

    def fy(node: str, y: float) -> float:
        n = d.nodes[node]
        return round((y - n.y) / n.h, 4)

    # sign in <-> home, sign in <-> register
    d.edge("s01", (1, 0.3), "s03", (0, fy("s03", 227)), "Sign in button\n(email found)", label_at=(390, 205))
    d.edge("s03", (0, fy("s03", 263)), "s01", (1, 0.7), "Sign out link", label_at=(390, 280))
    d.edge("s01", (0.3, 1), "s02", (0.3, 0), "Register\nbutton", label_at=(112, 395))
    d.edge("s02", (0.7, 0), "s01", (0.7, 1), "Save (valid)\nor Cancel", label_at=(208, 395))
    d.edge("s02", (1, 0.3), "s02", (1, 0.75), "Save with an empty or\nwrong field: show errors",
           points=[(330, 527), (330, 567.5)], label_at=(420, 547))
    # home <-> screens on the right
    forward = ["Start flight button", "LAND or More commands button", "Command log or Open log button", "Flight reports button"]
    back = ["Start flight or Cancel", "Send LAND or Cancel", "← Home link", "Back button"]
    for i, (sid, _, _) in enumerate(right):
        cy = 105 + i * 180
        d.edge("s03", (1, fy("s03", cy - 18)), sid, (0, 0.3), forward[i], label_at=(880, cy - 36))
        d.edge(sid, (0, 0.7), "s03", (1, fy("s03", cy + 18)), back[i], label_at=(880, cy + 36))
    d.edge("s03", (0, fy("s03", 390)), "s03", (0, fy("s03", 450)), "STOP button\n(sent at once)",
           points=[(470, 390), (470, 450)], label_at=(410, 420))
    # home: rejected gesture shows the error banner
    d.edge("s03", (0.35, 1), "s03", (0.65, 1), "Gesture from another person:\n\"Command ignored\" banner",
           points=[(604, 735), (676, 735)], label_at=(640, 768))
    return d


def main() -> None:
    for screen in [sign_in(), register(), register(errors=True), home(), home(ignored=True), start_flight(),
                   send_command(), command_log(), reports()]:
        screen.save(SCREENS)
        print("wrote", (SCREENS / screen.name).relative_to(ROOT), "(.drawio + .png)")
    nav = navigation()
    nav.save(UI, nav.name)
    print("wrote", (UI / nav.name).relative_to(ROOT), "(.drawio + .png)")


if __name__ == "__main__":
    main()
