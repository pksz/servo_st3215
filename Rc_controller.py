import time
import serial
import crsf_reader as crsf
import custom_control as cc

RX_PORT = "COM5"            # receiver port (or "/dev/serial0" on the Pi)
RX_BAUD = 420000

MAX_SPEED   = 2000          # steps/s at full stick (ST3215 max is about 3400)
DEADBAND    = 40            # microseconds around centre treated as zero
ACC         = 50
INVERT_LEFT = False         # flip if forward spins the wrong way
SEND_PERIOD = 0.05          # send to the servo at most 20 times per second

SPEED_CH = 1                # channel index: 1 = pitch (self-centring stick)
ARM_CH   = 4                # channel index: AUX1 switch


def stick_to_speed(us):
    offset = us - 1500
    if abs(offset) < DEADBAND:
        return 0
    sign = 1 if offset > 0 else -1
    scaled = (abs(offset) - DEADBAND) / (512 - DEADBAND)
    speed = int(sign * min(1.0, scaled) * MAX_SPEED)
    return -speed if INVERT_LEFT else speed


def stop_wheel():
    cc.packetHandler.WriteSpec(cc.SCS_ID, 0, ACC)


def main():
    # servo side
    if not cc.portHandler.openPort() or not cc.portHandler.setBaudRate(cc.BAUD):
        print("Failed to open the servo port")
        return
    cc.set_mode(1)
    stop_wheel()

    # receiver side
    rx = serial.Serial(RX_PORT, RX_BAUD, timeout=0.05)
    print("Flip the arm switch LOW first, then HIGH to drive. Ctrl+C to quit.")

    last_rc = 0.0
    last_send = 0.0
    last_speed = 0
    lost = False
    can_arm = False          # must see the switch low before arming is allowed

    try:
        for ftype, payload in crsf.read_frames(rx):
            now = time.monotonic()

            if ftype == crsf.TYPE_RC_CHANNELS and len(payload) >= 22:
                last_rc = now
                lost = False
                ch = [crsf.to_us(v) for v in crsf.unpack_channels(payload)]

                sw_high = ch[ARM_CH] > 1700
                if not sw_high:
                    can_arm = True
                armed = sw_high and can_arm

                target = stick_to_speed(ch[SPEED_CH]) if armed else 0

                if now - last_send >= SEND_PERIOD and abs(target - last_speed) >= 10:
                    cc.packetHandler.WriteSpec(cc.SCS_ID, target, ACC)
                    last_speed = target
                    last_send = now
                    print(f"armed={armed}  speed={target}")

            # signal-loss check (also runs on the idle heartbeats)
            if last_rc and now - last_rc > crsf.FAILSAFE_TIMEOUT_S and not lost:
                print("!!! SIGNAL LOST - stopping wheel !!!")
                stop_wheel()
                last_speed = 0
                can_arm = False      # require re-arming after a loss
                lost = True
    except KeyboardInterrupt:
        pass
    finally:
        stop_wheel()
        cc.packetHandler.write1ByteTxRx(cc.SCS_ID, cc.REG_TORQUE, 0)
        rx.close()
        cc.portHandler.closePort()


if __name__ == "__main__":
    main()