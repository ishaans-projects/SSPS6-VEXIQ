# Jerry X — Robot Guide & Driver Manual

**Robot Name:** Jerry X  
**Team:** Team 6 — Sam Sherratt VEX Team  
**Platform:** VEX IQ (2nd Generation)  
**Programming Language:** VEXcode IQ Python  

---

## 1. Overview

Hi! We are **Team 6** from the **Sam Sherratt VEX Team**, and we built and coded **Jerry X**!  
**Jerry X** is our VEX IQ competition robot. We wrote our code in Python so Jerry X can drive smoothly with two drive motors, lift game pieces with an arm that locks in the air so it doesn't fall down, open and close the claw with just one button, and use a Touch LED light to warn us with sirens and beeps if a wire ever pops out!

---
## 2. Setup

before running this robot hear are some things you have to do for best performance
  *keep claw Closed
  *keep arm at most bottom it can go
  *listen to alarm unless you specifically want disconnected
  *to charge remove jerryX sign

## 3. Port Map & Hardware Configuration

Here is where we plugged everything into the VEX IQ Brain and how we set each part up in our code:

| Port | Device Name | Device Type | Configuration Details |
| :--- | :--- | :--- | :--- |
| **Port 4** | `ClawMotor` | Smart Motor | Normal direction (`False`), 1-second move timeout so it never gets stuck |
| **Port 5** | `ArmMotor` | Smart Motor | Reversed (`True`) so pressing Up actually lifts the arm up, plus `HOLD` mode |
| **Port 7** | `left_drive_smart` | Smart Motor | Normal direction (`False`), `1:3` gear ratio (`0.333`) |
| **Port 10** | `check` | Touch LED | Status light & tap button to silence our wire alarm |
| **Port 12** | `right_drive_smart` | Smart Motor | Reversed (`True`) so both wheels spin forward together, `1:3` gear ratio (`0.333`) |
| **Internal** | `brain_inertial` | Inertial Sensor | Built-in gyro inside the Brain that calibrates when we start |

---

## 4. Driver Controls

Here is how we drive **Jerry X** with the controller:

| Controller Input | Action | Behavior |
| :--- | :--- | :--- |
| **Left Joystick (`Axis A` + `Axis B`)** | **Drive & Steer** | Arcade driving (`left = A + B`, `right = A - B`) with a `5%` deadband so tiny stick wiggles don't make it creep |
| **L-Up (`buttonLUp`)** | **Raise Arm** | Spins `ArmMotor` forward while we hold the button |
| **L-Down (`buttonLDown`)** | **Lower Arm** | Spins `ArmMotor` in reverse while we hold the button |
| **L-Up / L-Down Released** | **Hold Arm** | Stops `ArmMotor` and locks it in place using `HOLD` mode |
| **R-Up (`buttonRUp`)** | **Toggle Claw** | Press once to open (`-70°`), press again to close (`21°`) |

---

## 5. Startup Sequence (`init`)

When we press **Start** on the VEX IQ Brain, **Jerry X** runs a 3-step checklist before we start driving:

1. **Inertial Calibration (`calibrate_drivetrain`):** We leave the robot super still for about 2 seconds while the Brain screen says `"Calibrating Inertial"` so the gyro knows which way is straight.
2. **Pre-Match Wire Check (`check_all_start`):**
   * Checks **Ports 4, 5, 7, and 12** to make sure all four motors are plugged in.
   * If any cable came loose in the pit, the Brain plays a **siren**, prints the missing port on the screen, and blinks the **Touch LED (Port 10) Red** until we plug it back in or tap the Touch LED to keep going.
3. **Motor Zeroing & Claw Close (`init`):**
   * Resets the rotation counters on `left_drive_smart`, `right_drive_smart`, and `ArmMotor` to `0°`.
   * Turns on `ArmMotor.set_stopping(HOLD)` so the arm doesn't sag down when carrying heavy pieces.
   * Sets `ClawMotor` timeout to `1 second`, resets its position to `0°`, and closes the claw to `21°` (`x = 0`) so it's ready to start.

---

## 6. Touch LED Status & Wire Alarm (`Port 10`)

During a match or practice run, our **Touch LED (`check` on Port 10)** acts like a health monitor for the claw motor (`Port 4`):

| Touch LED State | Brain Sound & Screen | Meaning & What We Do |
| :--- | :--- | :--- |
| **Solid Green** | Silent, clear screen | **All Systems OK** (or we tapped to acknowledge the alarm). Ready to drive! |
| **Blinking Red** | Siren + periodic beep; warning message on Brain screen | **Port 4 (`ClawMotor`) Disconnected!** Plug the Smart Cable back into Port 4, or tap the Touch LED to mute the alarm. |

### How Acknowledgement Works
* **Automatic Reset:** When we plug the `ClawMotor` cable back into Port 4, `ClawMotor.installed()` turns `True` again, the warning clears by itself, and the Touch LED goes back to **Solid Green**.
* **Manual Acknowledgement:** If a wire pops out mid-match and we don't have time to plug it back in, we tap the **Touch LED (Port 10)** after the first two blinks (`alarm_cycles >= 2`). The screen clears, the beeping stops, and `claw_ok` becomes `True` so the light turns back to **Solid Green**.
* **Re-Arming:** Once we plug the wire back in, `acknowledged` resets back to `False` so the alarm will work again if the cable ever loosens later.

---

## 7. Deep Dive: How Our Python Code Works

We split our code into **chunks** (functions and background threads) so the Brain can drive, move the arm, toggle the claw, and watch for loose wires all at the exact same time:

### Chunk 1: Device Setup & Gyro Calibration (`calibrate_drivetrain()`)
* First, we import the `vex` library and create Python objects for every motor, the controller, the inertial sensor, and `check = Touchled(Ports.PORT10)`.
* Notice that `ArmMotor` and `right_drive_smart` have `True` in their setup—that reverses their spin direction in code so we don't have to use negative numbers everywhere!
* `calibrate_drivetrain()` tells `brain_inertial.calibrate()` to run and uses a `while brain_inertial.is_calibrating():` loop to wait until it finishes before clearing the screen.

### Chunk 2: Background Driving & Arm Control (`rc_auto_loop_function_controller()`)
* We run this function inside a **Thread** (`rc_auto_loop_thread_controller = Thread(...)`). A Thread is like giving the Brain a second mini-brain so driving never pauses while the claw or Touch LED is doing something!
* Every `20 milliseconds` (50 times per second), it calculates arcade steering:
  * `drivetrain_left_side_speed = axisA + axisB`
  * `drivetrain_right_side_speed = axisA - axisB`
* If both speeds are less than `5%` (`abs(...) < 5`), it stops the drive motors so joystick drift doesn't move the robot.
* It also checks `controller.buttonLUp.pressing()` and `controller.buttonLDown.pressing()` to spin `ArmMotor` forward or backward, and calls `ArmMotor.stop()` as soon as we let go.

### Chunk 3: Startup Wire Check & Motor Zeroing (`check_all_start()` & `init()`)
* `check_all_start()` uses `.installed()` on all 4 motors (`left_drive_smart`, `right_drive_smart`, `ArmMotor`, `ClawMotor`). If any motor returns `False`, it loops `while not check.pressing():` to blink the Touch LED red until we fix it or tap to skip.
* `init()` runs right after that to zero all motor encoders (`set_position(0, DEGREES)`), lock `ArmMotor` with `HOLD`, give `ClawMotor` a `1 second` timeout, and close the claw to `21°`.

### Chunk 4: Background Wire Watchdog (`check_wires()` & `on_touchled_pressed()`)
* We created a second **Thread** (`wire_monitor = Thread(check_wires)`) that checks `Port 4` every `100–250 ms`.
* We used boolean (`True`/`False`) variables to track what's happening:
  * `claw_ok = ClawMotor.installed() or acknowledged` — This lets our code pretend Port 4 is fine once we tap the Touch LED!
  * `alarm_cycles` counts how many times the light has blinked red. In `on_touchled_pressed()`, we check `if claw_missing and alarm_cycles >= 2:` so an accidental brush of our hand right as the wire disconnects won't silence the alarm before we hear it.

### Chunk 5: One-Button Claw Toggle (`Toggle()` & Main `while True` Loop)
* At the bottom of our program, `Toggle()` uses a variable `x` as a flip-flop switch:
  * If `x == 0`, it sets `x = 1` and runs `ClawMotor.spin_to_position(-38, DEGREES)` to open.
  * Else (`x == 1`), it sets `x = 0` and runs `ClawMotor.spin_to_position(21, DEGREES)` to close.
* Inside our main `while True:` loop, whenever `controller.buttonRUp.pressing()` is `True`, it calls `Toggle()` and then waits in `while controller.buttonRUp.pressing():` until we lift our finger so one button tap only toggles the claw once!

---

## 8. Quick Troubleshooting

* **Robot drifts when driving straight:** Make sure the robot is completely still during the `"Calibrating Inertial"` screen at startup.
* **Touch LED blinks red immediately on start:** Check the Smart Cable on the port listed on the Brain screen (`P4`, `P5`, `P7`, or `P12`) and make sure the plastic clip clicks firmly into the port.
* **Claw doesn't move when pressing `R-Up`:** Check if Port 4 is plugged in and make sure the claw isn't jammed against a game piece or beam (our 1-second timeout stops the motor safely so the code never freezes).
