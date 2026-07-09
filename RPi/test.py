import time
from adafruit_servokit import ServoKit
import lgpio

# Set channels to the number of servo channels on your kit.
# 8 for FeatherWing, 16 for Shield/HAT/Bonnet.
kit = ServoKit(channels=8)

# Setup GPIO mode

def move_servo_slowly(servo, start_angle, end_angle, step=1, delay=0.02):
    if start_angle < end_angle:
        for angle in range(start_angle, end_angle + 1, step):
            kit.servo[servo].angle = angle
            time.sleep(delay)
    else:
        for angle in range(start_angle, end_angle - 1, -step):
            kit.servo[servo].angle = angle
            time.sleep(delay)


move_servo_slowly(0, 0, 130)

time.sleep(3)

kit.servo[0].angle = 0




