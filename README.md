# Jerry X — Robot Guide & Driver Manual

**Robot Name:** Jerry X  
**Team:** Team 6 — Sam Sherratt VEX Team  
**Platform:** VEX IQ (2nd Generation)  
**Programming Language:** VEXcode IQ Python  

---

## 1. Overview

**Jerry X** is a VEX IQ competition robot built by **Team 6** of the **Sam Sherratt VEX Team**. It features a two-motor SmartDrive drivetrain with built-in inertial calibration, a motorized lift arm with active hold braking, a one-button toggle claw, and an automated Smart Cable diagnostic system powered by a Touch LED status indicator.

---

## 2. Port Map & Hardware Configuration

| Port | Device Name | Device Type | Configuration Details |
| :--- | :--- | :--- | :--- |
| **Port 4** | `ClawMotor` | Smart Motor | Normal direction (`False`), 1-second move timeout |
| **Port 5** | `ArmMotor` | Smart Motor | Reversed (`True`), `HOLD` stopping mode |
| **Port 7** | `left_drive_smart` | Smart Motor | Normal direction (`False`), 1:3 gear ratio (`0.333`) |
| **Port 10** | `check` | Touch LED | Status indicator & alarm acknowledgement button |
| **Port 12** | `right_drive_smart` | Smart Motor | Reversed (`True`), 1:3 gear ratio (`0.333`) |
| **Internal** | `brain_inertial` | Inertial Sensor | Calibrated automatically at startup |

---

## 3. Driver Controls

| Controller Input | Action | Behavior |
| :--- | :--- | :--- |
| **Left Joystick (`Axis A` + `Axis B`)** | **Drive & Steer** | Arcade-style driving (`left = A + B`, `right = A - B`) with a `5%` deadband |
| **L-Up (`buttonLUp`)** | **Raise Arm** | Spins `ArmMotor` forward while held |
| **L-Down (`buttonLDown`)** | **Lower Arm** | Spins `ArmMotor` in reverse while held |
| **L-Up / L-Down Released** | **Hold Arm** | Stops `ArmMotor` and locks position using `HOLD` mode |
| **R-Up (`buttonRUp`)** | **Toggle Claw** | Press once to open (`-38°`), press again to close (`21°`) |

---

## 4. Startup Sequence (`init`)

When the program starts on the VEX IQ Brain, **Jerry X** runs through an automatic setup sequence before driver control begins:

1. **Inertial Calibration:** Keep the robot completely still while the Brain screen displays `"Calibrating Inertial"`.
2. **Pre-Match Wire Check (`check_all_start`):**
   * Checks **Ports 4, 5, 7, and 12** to verify all four motors are plugged in.
   * If any cable is unplugged, the Brain plays a siren, displays the missing port on screen, and blinks the **Touch LED (Port 10) Red** until you plug it in or tap the Touch LED to continue.
3. **Motor Zeroing & Claw Close (`init`):**
   * Resets encoder positions on `left_drive_smart`, `right_drive_smart`, and `ArmMotor` to `0°`.
   * Sets `ArmMotor` stopping mode to `HOLD` so the arm does not sag under load.
   * Sets `ClawMotor` timeout to `1 second`, zeroes its reference, and closes the claw to `21°` (`x = 0`).

---

## 5. Touch LED Status & Wire Alarm (`Port 10`)

During a match or practice run, the **Touch LED (`check` on Port 10)** acts as a live status light and disconnect alarm for the claw motor (`Port 4`):

| Touch LED State | Brain Sound & Screen | Meaning & What to Do |
| :--- | :--- | :--- |
| **Solid Green** | Silent, clear screen | **All Systems OK** (or alarm has been acknowledged). Ready to drive. |
| **Blinking Red** | Siren + periodic beep; warning message on Brain screen | **Port 4 (`ClawMotor`) Disconnected!** Plug the Smart Cable back into Port 4, or tap the Touch LED to silence the alarm. |

### How Acknowledgement Works
* **Automatic Reset:** If you plug the `ClawMotor` cable back into Port 4, the warning clears automatically and the Touch LED returns to **Solid Green**.
* **Manual Acknowledgement:** If a wire comes loose mid-match and you cannot plug it back in right away, tap the **Touch LED (Port 10)** after the first two blinks (`alarm_cycles >= 2`). The Brain screen clears, the beeping stops, and the Touch LED turns back to **Solid Green** (`claw_ok = True`).
* **Re-Arming:** Once the wire is plugged back in, the system automatically resets so it will alert you again if the cable ever loosens later.

---

## 6. Code Structure Summary

* **`calibrate_drivetrain()`:** Calibrates the internal gyro/inertial sensor at boot.
* **`rc_auto_loop_function_controller()`:** Background thread reading joysticks (`Axis A`, `Axis B`) and left shoulder buttons (`L-Up`, `L-Down`) every `20 ms`.
* **`check_all_start()` & `init()`:** Verifies all four motor ports at startup, resets motor angles to `0°`, enables arm `HOLD`, and closes the claw.
* **`check_wires()` & `on_touchled_pressed()`:** Background thread monitoring `Port 4` and handling Touch LED visual/audio alerts and tap-to-acknowledge logic.
* **`Toggle()`:** Main loop function triggered by `R-Up` that switches `ClawMotor` between closed (`21°`) and open (`-38°`).

---

## 7. Quick Troubleshooting

* **Robot drifts when driving straight:** Make sure the robot is completely still during the `"Calibrating Inertial"` screen at startup.
* **Touch LED blinks red immediately on start:** Check the Smart Cable on the port listed on the Brain screen (`P4`, `P5`, `P7`, or `P12`) and make sure the connector tab clicks firmly into place.
* **Claw doesn't move when pressing `R-Up`:** Check if Port 4 is plugged in and confirm the claw isn't jammed against a game piece or beam (the 1-second timeout prevents the motor from stalling the program).


