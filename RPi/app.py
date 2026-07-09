import socket
from adafruit_servokit import ServoKit
import time
import RPi.GPIO as GPIO
import smbus

# LCD
I2C_ADDR = 0x27  # I2C device address for the LCD
LCD_WIDTH = 16    # Maximum characters per line
LCD_CHR = 1
LCD_CMD = 0
LCD_LINE_1 = 0x80
LCD_LINE_2 = 0xC0
LCD_BACKLIGHT = 0x08
ENABLE = 0b00000100
E_PULSE = 0.0005
E_DELAY = 0.0005

# Setup GPIO mode
GPIO.setmode(GPIO.BCM)

# Define GPIO pins for the sensor
TRIG = 23
ECHO = 24

# Setup GPIO pins
GPIO.setup(TRIG, GPIO.OUT)
GPIO.setup(ECHO, GPIO.IN)

# Initialize ServoKit with the detected I2C address
kit = ServoKit(channels=16)  # Use the correct I2C address for the PCA9685

class LCD:
    def __init__(self, i2c_addr):
        self.i2c_addr = i2c_addr
        self.bus = smbus.SMBus(1)

    def init_LCD(self):
        try:
            self.send_instruction(0x33)
            self.send_instruction(0x32)
            self.send_instruction(0x28)
            self.send_instruction(0x0C)
            self.send_instruction(0x06)
            self.clear_display()
        except Exception as e:
            print("LCD initialization failed:", e)

    def send_byte_with_e_toggle(self, bits):
        try:
            self.bus.write_byte(I2C_ADDR, (bits | ENABLE))
            time.sleep(E_PULSE)
            self.bus.write_byte(I2C_ADDR, (bits & ~ENABLE))
            time.sleep(E_DELAY)
        except Exception as e:
            print("Error sending byte with E toggle:", e)

    def set_data_bits(self, bits, mode):
        upper_nibble = (bits & 0xF0) | mode | LCD_BACKLIGHT
        lower_nibble = ((bits << 4) & 0xF0) | mode | LCD_BACKLIGHT
        self.send_byte_with_e_toggle(upper_nibble)
        self.send_byte_with_e_toggle(lower_nibble)

    def send_instruction(self, byte):
        self.set_data_bits(byte, LCD_CMD)

    def send_character(self, byte):
        self.set_data_bits(byte, LCD_CHR)

    def send_string(self, message, line, pos):
        if line == 1:
            self.send_instruction(LCD_LINE_1 + pos)
        elif line == 2:
            self.send_instruction(LCD_LINE_2 + pos)
        for char in message:
            self.send_character(ord(char))

    def clear_display(self):
        self.send_instruction(0x01)
        time.sleep(0.002)

def move_servo_slowly(servo, start_angle, end_angle, step=1, delay=0.01):
    if start_angle < end_angle:
        for angle in range(start_angle, end_angle + 1, step):
            kit.servo[servo].angle = angle
            time.sleep(delay)
    else:
        for angle in range(start_angle, end_angle - 1, -step):
            kit.servo[servo].angle = angle
            time.sleep(delay)


def measure_distance():
    # Ensure trigger is low
    GPIO.output(TRIG, False)
    time.sleep(2)  # Let the sensor settle

    # Send 10us pulse to trigger
    GPIO.output(TRIG, True)
    time.sleep(0.00001)
    GPIO.output(TRIG, False)
    
    # Measure the time between sending and receiving the echo
    start_time = time.time()
    stop_time = time.time()
    
    while GPIO.input(ECHO) == 0:
        start_time = time.time()
    
    while GPIO.input(ECHO) == 1:
        stop_time = time.time()
    
    # Calculate distance
    elapsed_time = stop_time - start_time
    distance = (elapsed_time * 34300) / 2  # Speed of sound: 34300 cm/s
    
    return distance

def start_server(host='0.0.0.0', port=65432):
    lcd = LCD(I2C_ADDR)
    lcd.init_LCD()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((host, port))
        s.listen()
        print(f"Server listening on {host}:{port}")
        while True:
            conn, addr = s.accept()
            with conn:
                print(f"Connected by {addr}")
                while True:
                    data = conn.recv(1024)
                    if not data:
                        break
                    type = data.decode()
                    print(f"Received: {type}")
                    if type == "Rest":
                        distanceRest = measure_distance()
                        if distanceRest>=30:
                            lcd.send_string("Type: Rest", 1, 0)
                            move_servo_slowly(0, 0, 140)
                            time.sleep(3)
                            kit.servo[0].angle = 0
                            lcd.clear_display()
                        else:
                            lcd.send_string("Please empty:", 1, 0)
                            lcd.send_string("Rest", 2, 5)
                            time.sleep(5)
                            lcd.clear_display()

                    elif type == "PMD":
                        distancePMD = measure_distance()
                        if distancePMD>=30:
                            lcd.send_string("Type: PMD", 1, 0)
                            move_servo_slowly(0, 0, 140)
                            time.sleep(3)
                            kit.servo[0].angle = 0
                            lcd.clear_display()
                        else:
                            lcd.send_string("Please empty:", 1, 0)
                            lcd.send_string("PMD", 2, 5)
                            time.sleep(5)
                            lcd.clear_display()
                    elif type == "Paper":
                        distancePaper = measure_distance()
                        if distancePaper>=30:
                            lcd.send_string("Type: Paper", 1, 0)
                            move_servo_slowly(0, 0, 140)
                            time.sleep(3)
                            kit.servo[0].angle = 0
                            lcd.clear_display()
                        else:
                            lcd.send_string("Please empty:", 1, 0)
                            lcd.send_string("Paper", 2, 5)
                            time.sleep(5)
                            lcd.clear_display()
                    break
                print(f"Connection with {addr} closed")

if __name__ == "__main__":
    start_server()
