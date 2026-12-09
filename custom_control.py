#!/usr/bin/env python
#
# *********     Gen Write Example      *********
#
#
# Available ST Servo model on this example : All models using Protocol ST
# This example is tested with a ST Servo(ST3215), and an URT
#
# Created for the purpose of learning how to use the stServo library and the ST Servo.
# goals->
# 1 -> change the mode of operation->done
# 2 -> set rortation triggers which correspond tpo a specfic rotation (0/90/180)-deffered
# 3 -> forward and backward rotation of the servo in wheel mode
# 4 -> change accelaration in wheel mode

import sys
import os

if os.name == 'nt':
    import msvcrt
    def getch():
        return msvcrt.getch().decode()
else:
    import sys, tty, termios
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    def getch():
        try:
            tty.setraw(sys.stdin.fileno())
            ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch


sys.path.append("..")
from scservo_sdk import *  

SCS_ID                      = 1                 # SC Servo ID : 1
BAUDRATE                    = 1000000           # SC Servo default baudrate : 1000000
DEVICENAME                  = 'COM5'    # Check which port is being used on your controller
                                                # ex) Windows: "COM1"   Linux: "/dev/ttyUSB0" Mac: "/dev/tty.usbserial-*"
SCS_MINIMUM_POSITION_VALUE  = 0           # SC Servo will rotate between this value
SCS_MAXIMUM_POSITION_VALUE  = 4095
SCS_MOVING_SPEED            = 2400        # SC Servo moving speed
SCS_MOVING_ACC              = 50          # SC Servo moving acc
REG_PWM                     = 0X2C        # SC Servo PWM register address
REG_MODE                    = 0x21     #OPERTAION MODE register address(0,1,2,3)
REG_TORQUE                  = 0x28      #TORQUE ENABLE/DISABLE register address(0,1)
REG_LOCK                    = 0x37      #SRAM LOCK register address(0,1)
REG_MIN_ANGLE = 0x09   # 2 bytes
REG_MAX_ANGLE = 0x0B   # 2 bytes

# mode change
# Mode	Behavior	    Value   register	Direction bit
# 0	    Go to angle	    0x2A	n/a
# 1	    Spin at set     speed	0x2E	    BIT15
# 2	    Raw PWM power	0x2C	BIT10
# 3	    Move N steps	0x2A	BIT15
portHandler = PortHandler(DEVICENAME)
packetHandler = sms_sts(portHandler)

def stop():     #stops the servo and sets speed and PWM to 0
    packetHandler.write1ByteTxRx( SCS_ID, REG_TORQUE, 0)   # torque off
    packetHandler.write2ByteTxRx( SCS_ID, REG_PWM, 0)      # clear PWM

def set_mode(mode):   #sets the operation mode of the servo
    stop()
    time.sleep(0.1)
    packetHandler.write1ByteTxRx( SCS_ID, REG_LOCK, 0)   # unlock EEPROM
    if mode == 0:  # make sure normal limits are in place
        packetHandler.write2ByteTxRx( SCS_ID, REG_MIN_ANGLE, 0)
        packetHandler.write2ByteTxRx( SCS_ID, REG_MAX_ANGLE, 4095)
    packetHandler.write1ByteTxRx( SCS_ID, REG_MODE, mode)
    packetHandler.write1ByteTxRx(SCS_ID, REG_LOCK, 1)   # lock EEPROM
    packetHandler.write1ByteTxRx(SCS_ID, REG_TORQUE, 1)
    time.sleep(0.05)
    


def change_operation_mode():
    if portHandler.openPort():
        print("Succeeded to open the port")
    else:
        print("Failed to open the port")
        print("Press any key to terminate...")
        getch()
        quit()

    print("set operation mode")
    key_to_mode = {"0": 0, "1": 1, "2": 2}
    names = {0: "Position", 1: "Constant speed", 2: "PWM open-loop"}
    print("""# Mode	Behavior	    Value   register	Direction bit
# 0	    Go to angle	    0x2A	n/a
# 1	    Spin at set     speed	0x2E	    BIT15
# 2	    Raw PWM power	0x2C	BIT10
# 3	    Move N steps	0x2A	BIT15  (disabled)""")

    try:
        while True:
            
            key = getch()
            if key in key_to_mode:
                mode = key_to_mode[key]
                set_mode(mode)
                print(f"Switched to mode {mode}: {names[mode]}")

                # Optional: do something in the new mode
                if mode == 0:
                    packetHandler.WritePosEx(SCS_ID, 2048, 1000, 50)
                elif mode == 1:
                    packetHandler.WriteSpec(SCS_ID, 500, 50)
                elif mode == 2:
                    packetHandler.write2ByteTxRx( SCS_ID, REG_PWM, 300)
            elif key in ("q", "\x03"):   # q or Ctrl+C
                break
    finally:
        stop()



    portHandler.closePort()

if __name__ == '__main__':
    change_operation_mode()