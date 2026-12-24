
#region VEXcode Generated Robot Configuration
from vex import *
import urandom
import math

# Brain should be defined by default
brain=Brain()

# Robot configuration code
brain_inertial = Inertial()
ArmMotor = Motor(Ports.PORT5, True)
ClawMotor = Motor(Ports.PORT4, False)
controller = Controller()
left_drive_smart = Motor(Ports.PORT7, 0.3333333333333333, False)
right_drive_smart = Motor(Ports.PORT12, 0.3333333333333333, True)

drivetrain = SmartDrive(left_drive_smart, right_drive_smart, brain_inertial, 200)
check = Touchled(Ports.PORT10)

# generating and setting random seed
def initializeRandomSeed():
    wait(100, MSEC)
    xaxis = brain_inertial.acceleration(XAXIS) * 1000
    yaxis = brain_inertial.acceleration(YAXIS) * 1000
    zaxis = brain_inertial.acceleration(ZAXIS) * 1000
    systemTime = brain.timer.system() * 100
    urandom.seed(int(xaxis + yaxis + zaxis + systemTime)) 
    
# Initialize random seed 
initializeRandomSeed()

vexcode_initial_drivetrain_calibration_completed = False
def calibrate_drivetrain():
    # Calibrate the Drivetrain Inertial
    global vexcode_initial_drivetrain_calibration_completed
    sleep(200, MSEC)
    brain.screen.print("Calibrating")
    brain.screen.next_row()
    brain.screen.print("Inertial")
    brain_inertial.calibrate()
    while brain_inertial.is_calibrating():
        sleep(25, MSEC)
    vexcode_initial_drivetrain_calibration_completed = True
    brain.screen.clear_screen()
    brain.screen.set_cursor(1, 1)

# Calibrate the Drivetrain
calibrate_drivetrain()

# define variables used for controlling motors based on controller inputs
controller_left_shoulder_control_motors_stopped = True
drivetrain_needs_to_be_stopped_controller = False

# define a task that will handle monitoring inputs from controller
def rc_auto_loop_function_controller():
    global drivetrain_needs_to_be_stopped_controller, controller_left_shoulder_control_motors_stopped, remote_control_code_enabled
    # process the controller input every 20 milliseconds
    # update the motors based on the input values
    while True:
        if remote_control_code_enabled:
            
            # calculate the drivetrain motor velocities from the controller joystick axies
            # left = axisA + axisB
            # right = axisA - axisB
            drivetrain_left_side_speed = controller.axisA.position() + controller.axisB.position()
            drivetrain_right_side_speed = controller.axisA.position() - controller.axisB.position()
            
            # check if the values are inside of the deadband range
            if abs(drivetrain_left_side_speed) < 5 and abs(drivetrain_right_side_speed) < 5:
                # check if the motors have already been stopped
                if drivetrain_needs_to_be_stopped_controller:
                    # stop the drive motors
                    left_drive_smart.stop()
                    right_drive_smart.stop()
                    # tell the code that the motors have been stopped
                    drivetrain_needs_to_be_stopped_controller = False
            else:
                # reset the toggle so that the deadband code knows to stop the motors next
                # time the input is in the deadband range
                drivetrain_needs_to_be_stopped_controller = True
            
            # only tell the left drive motor to spin if the values are not in the deadband range
            if drivetrain_needs_to_be_stopped_controller:
                left_drive_smart.set_velocity(drivetrain_left_side_speed, PERCENT)
                left_drive_smart.spin(FORWARD)
            # only tell the right drive motor to spin if the values are not in the deadband range
            if drivetrain_needs_to_be_stopped_controller:
                right_drive_smart.set_velocity(drivetrain_right_side_speed, PERCENT)
                right_drive_smart.spin(FORWARD)
            # check the buttonLUp/buttonLDown status
            # to control ArmMotor
            if controller.buttonLUp.pressing():
                ArmMotor.spin(FORWARD)
                controller_left_shoulder_control_motors_stopped = False
            elif controller.buttonLDown.pressing():
                ArmMotor.spin(REVERSE)
                controller_left_shoulder_control_motors_stopped = False
            elif not controller_left_shoulder_control_motors_stopped:
                ArmMotor.stop()
                # set the toggle so that we don't constantly tell the motor to stop when
                # the buttons are released
                controller_left_shoulder_control_motors_stopped = True
        # wait before repeating the process
        wait(20, MSEC)

# define variable for remote controller enable/disable
remote_control_code_enabled = True

rc_auto_loop_thread_controller = Thread(rc_auto_loop_function_controller)

#endregion VEXcode Generated Robot Configuration

x = 0
acknowledged = False
claw_ok = True
claw_missing = False
alarm_cycles = 0

ARM_MAX_DEGREES = -272.0
ARM_MAX_CM = 27.3

def check_all_start():
    start_missing = ""
    if not left_drive_smart.installed():
        start_missing = "P7 LeftDrive"
    elif not right_drive_smart.installed():
        start_missing = "P12 RightDrive"
    elif not ArmMotor.installed():
        start_missing = "P5 ArmMotor"
    elif not ClawMotor.installed():
        start_missing = "P4 ClawMotor"

    if start_missing != "":
        brain.play_sound(SoundType.SIREN)
        brain.screen.clear_screen()
        brain.screen.set_cursor(1, 1)
        brain.screen.print("START WARN:")
        brain.screen.set_cursor(2, 1)
        brain.screen.print(start_missing)
        brain.screen.set_cursor(3, 1)
        brain.screen.print("not connected!")
        brain.screen.set_cursor(4, 1)
        brain.screen.print("Tap TouchLED to")
        brain.screen.set_cursor(5, 1)
        brain.screen.print("continue.")
        while not check.pressing():
            check.set_color(Color.RED)
            wait(200, MSEC)
            check.off()
            wait(200, MSEC)
        while check.pressing():
            wait(20, MSEC)
        brain.screen.clear_screen()
        brain.screen.set_cursor(1, 1)

def init():
    global x
    check_all_start()
    left_drive_smart.set_position(0, DEGREES)
    right_drive_smart.set_position(0, DEGREES)
    ArmMotor.set_position(0, DEGREES)
    ArmMotor.set_stopping(HOLD)
    ClawMotor.set_timeout(1, SECONDS)
    ClawMotor.set_position(0, DEGREES)
    ClawMotor.spin_to_position(21, DEGREES)
    x = 0

init()

def check_wires():
    global acknowledged, claw_ok, claw_missing, alarm_cycles

    while True:
        if ClawMotor.installed():
            acknowledged = False

        claw_ok = ClawMotor.installed() or acknowledged

        if not claw_ok:
            if not claw_missing:
                claw_missing = True
                alarm_cycles = 0
                brain.play_sound(SoundType.SIREN)
                brain.screen.clear_screen()
                brain.screen.set_cursor(1, 1)
                brain.screen.print("WARN: P4 ClawMotor")
                brain.screen.set_cursor(2, 1)
                brain.screen.print("disconnected!")
                brain.screen.set_cursor(3, 1)
                brain.screen.print("Plug it back in.")
                brain.screen.set_cursor(4, 1)
                brain.screen.print("Tap TouchLED to")
                brain.screen.set_cursor(5, 1)
                brain.screen.print("acknowledge.")

            alarm_cycles = alarm_cycles + 1
            check.set_color(Color.RED)
            brain.play_sound(SoundType.WRONG_WAY)
            wait(250, MSEC)
            check.off()
            wait(250, MSEC)
        else:
            if claw_missing:
                claw_missing = False
                alarm_cycles = 0
                brain.screen.clear_screen()
                brain.screen.set_cursor(1, 1)

            check.set_color(Color.GREEN)
            wait(100, MSEC)

def on_touchled_pressed():
    global acknowledged, claw_ok
    if claw_missing and alarm_cycles >= 2:
        acknowledged = True
        claw_ok = True
        brain.screen.clear_screen()
        brain.screen.set_cursor(1, 1)
        check.set_color(Color.GREEN)

check.pressed(on_touchled_pressed)
wire_monitor = Thread(check_wires)

def Toggle():
    global x
    if x == 0:
        x = 1
        ClawMotor.spin_to_position(-38, DEGREES)
    else:
        x = 0
        ClawMotor.spin_to_position(21, DEGREES)

def show_arm_height(unit):
    if claw_ok:
        deg = ArmMotor.position(DEGREES)
        if unit == "CM": 
            height_ = deg * (ARM_MAX_CM / ARM_MAX_DEGREES)
        if unit == "INCH":
            height_ = deg * (ARM_MAX_CM / ARM_MAX_DEGREES) / 2.54
        return height_*-1

while True:
    if controller.buttonRUp.pressing():
        Toggle()
        while controller.buttonRUp.pressing():
            wait(20, MSEC)
    brain.screen.set_cursor(1,1)
    brain.screen.print("ArmHeight: "+str(show_arm_height("CM"))+"cm")
    brain.screen.set_cursor(2,1)
    brain.screen.print("ArmHeight: "+str(show_arm_height("INCH"))+"in")
    wait(50, MSEC)
