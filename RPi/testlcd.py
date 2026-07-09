import time
import smbus
import subprocess

# LCD
I2C_ADDR  = 0x27 # I2C device address
LCD_WIDTH = 16    # Maximum characters per line
LCD_CHR = 1 # bit value for bit0; sets mode to Sending data
LCD_CMD = 0 # bit value for bit0; bit0 sets mode to Sending command
LCD_LINE_1 = 0x80   # Instruction to go to beginning of line 1
LCD_LINE_2 = 0xC0    # Instruction to go to beginning of line 2
LCD_BACKLIGHT  = 0x08 # Data bit value to turn backlight on
ENABLE = 0b00000100 # Enable bit value
E_PULSE = 0.0005
E_DELAY = 0.0005

class LCD:
   def __init__(self, i2c_addr):
       self.i2c_addr = i2c_addr
       self.bus = smbus.SMBus(1)

   def init_LCD(self):
       try:
           # Initialization sequence for 4-bit mode
           self.send_instruction(0x33)  # Initialize
           self.send_instruction(0x32)  # Set to 4-bit mode
           self.send_instruction(0x28)  # 2 Lines, 5x8 font
           self.send_instruction(0x0C)  # Display on, cursor off, blink off
           self.send_instruction(0x06)  # Increment cursor (shift cursor to right)
           self.clear_display()          # Clear display

       except Exception as e:
           print("LCD initialization failed:", e)

   def send_byte_with_e_toggle(self, bits):
       # Send data to the LCD with enable toggling
       try:
           self.bus.write_byte(I2C_ADDR, (bits | ENABLE))   # Set the  enable signal high
           time.sleep(E_PULSE)
           self.bus.write_byte(I2C_ADDR, (bits & ~ENABLE))  # Set the enable signal low 
           time.sleep(E_DELAY)
       except Exception as e:
           print("Error sending byte with E toggle:", e)

   def set_data_bits(self, bits, mode):
       # Set data bits in 4-bit mode
       upper_nibble = (bits & 0xF0) | mode | LCD_BACKLIGHT  # Target the upper 4 bits of the byte
       lower_nibble = ((bits << 4) & 0xF0) | mode | LCD_BACKLIGHT   # Target the lower 4 bits of the byte
       self.send_byte_with_e_toggle(upper_nibble)
       self.send_byte_with_e_toggle(lower_nibble)

   def send_instruction(self, byte):
       # Send instruction to the LCD
       self.set_data_bits(byte, LCD_CMD)

   def send_character(self, byte):
       # Send character to the LCD
       self.set_data_bits(byte, LCD_CHR)

   def send_string(self, message, line, pos):
    if line == 1:
        self.send_instruction(LCD_LINE_1 + pos)
    elif line == 2:
        self.send_instruction(LCD_LINE_2 + pos)

    for char in message:
        self.send_character(ord(char))

   def clear_display(self):
       # Clear the LCD display
       self.send_instruction(0x01)
       time.sleep(0.002)  # Additional delay after clear display

def get_ip_addresses():
    try:
        output = subprocess.check_output(['ip', 'a'])
        output = output.decode('utf-8')
        wlan_ip = None
        eth_ip = None
        for line in output.splitlines():
            if 'inet ' in line:
                if 'wlan0' in line:
                    wlan_ip = line.split()[1].split('/')[0]
                elif 'eth0' in line:
                    eth_ip = line.split()[1].split('/')[0]
        return wlan_ip, eth_ip
    except subprocess.CalledProcessError as e:
        print(f"Error getting IP addresses: {e}")
        return None, None

lcd = LCD(I2C_ADDR)
lcd.init_LCD()

def main():
    global screen
    screen = 1
    while True:
            try:
                lcd.clear_display()
                lcd.send_string("hello",1,1)
                time.sleep(0.1)
            except KeyboardInterrupt:
                print("\nProgram terminated.")
                break
            except Exception as e:
                import traceback
                traceback.print_exc()
                break

if __name__ == '__main__':
    main()