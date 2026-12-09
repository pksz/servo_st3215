import custom_control as cc

SCS_ID       = cc.SCS_ID
packetHandler = cc.packetHandler
portHandler   = cc.portHandler
getch         = cc.getch

BASE_SPEED   = 2000    # steps/s (the ST3215 tops out around 3400)
TURN_STEP    = 200     # speed change per a/d press
MAX_SPEED    = 3000
ACC          = 50
INVERT_LEFT  = False   # flip if "forward" spins the wrong way

direction = 0          # 1 = forward, -1 = backward, 0 = stopped
turn_offset = 0        # negative = slower (turn left), positive = faster


def apply():
    if direction == 0:
        speed = 0
    else:
        magnitude = max(0, min(MAX_SPEED, BASE_SPEED + turn_offset))
        speed = direction * magnitude
    if INVERT_LEFT:
        speed = -speed
    packetHandler.WriteSpec(SCS_ID, speed, ACC)
    print(f"dir={direction:+d}  turn_offset={turn_offset:+d}  speed={speed}")


def main():
    global direction, turn_offset

    if not portHandler.openPort():
        print("Failed to open the port")
        return
    if not portHandler.setBaudRate(cc.BAUDRATE):
        print("Failed to set the baud rate")
        return

    cc.set_mode(1)
    apply()
    cc.set_mode(1)     # constant speed mode, once at startup
    apply()

    print("w = forward, s = backward, a = slower, d = faster, space = stop, q = quit")
    try:
        while True:
            key = getch().lower()
            if key == "w":
                direction, turn_offset = 1, 0
            elif key == "s":
                direction, turn_offset = -1, 0
            elif key == "a":
                turn_offset -= TURN_STEP
            elif key == "d":
                turn_offset += TURN_STEP
            elif key == " ":
                direction, turn_offset = 0, 0
            elif key in ("q", "\x03"):
                break
            else:
                continue
            apply()
    finally:
        packetHandler.WriteSpec(SCS_ID, 0, ACC)
        packetHandler.write1ByteTxRx(SCS_ID, cc.REG_TORQUE, 0)
        portHandler.closePort()


if __name__ == "__main__":
    
    main()