import RPi.GPIO as GPIO
import time

# Setup GPIO mode
GPIO.setmode(GPIO.BCM)

# Define GPIO pins for the sensors
SENSORS = [
    {'TRIG': 23, 'ECHO': 24},
    {'TRIG': 27, 'ECHO': 22},
    {'TRIG': 5,  'ECHO': 6}
]

# Setup GPIO pins for all sensors
for sensor in SENSORS:
    GPIO.setup(sensor['TRIG'], GPIO.OUT)
    GPIO.setup(sensor['ECHO'], GPIO.IN)

def measure_distance(sensor):
    TRIG = sensor['TRIG']
    ECHO = sensor['ECHO']
    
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

try:
    while True:
        for index, sensor in enumerate(SENSORS):
            distance = measure_distance(sensor)
            print(f"Sensor {index + 1} Distance: {distance:.2f} cm")
        time.sleep(1)

except KeyboardInterrupt:
    print("Measurement stopped by user")
    GPIO.cleanup()
