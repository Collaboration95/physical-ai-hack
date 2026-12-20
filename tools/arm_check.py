"""Read only the SO-101's torque, raw encoder and supply registers. Stop RUA first."""
import argparse
import subprocess

from serial import Serial
from serial.tools.list_ports import comports


def read(bus, motor, address, size):
    # STS3215 protocol 1, READ instruction. No writes to servo registers.
    packet = bytes([motor, 4, 2, address, size])
    bus.write(b"\xff\xff" + packet + bytes([~sum(packet) & 255]))
    reply = bus.read(size + 6)
    if (len(reply) != size + 6 or reply[:4] != bytes([255, 255, motor, size + 2])
            or sum(reply[2:]) % 256 != 255):
        raise SystemExit(f"Motor {motor} did not return a valid packet")
    if reply[4]:
        raise SystemExit(f"Motor {motor} returned status {reply[4]:#x}")
    return int.from_bytes(reply[5:-1], "little")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("serial", help="USB serial from so101 list")
    args = parser.parse_args()
    ports = [p.device for p in comports() if p.serial_number == args.serial]
    if len(ports) != 1:
        raise SystemExit("Expected one matching USB controller. Run so101 list.")
    port = ports[0]
    if subprocess.run(["lsof", "-t", port, port.replace("/cu.", "/tty.")],
                      capture_output=True).stdout:
        raise SystemExit("Serial port busy. Stop setup and RUA before checking.")
    with Serial(port, 1_000_000, timeout=0.2, exclusive=True) as bus:
        for motor in range(1, 7):
            torque = read(bus, motor, 40, 1)
            position = read(bus, motor, 56, 2)
            voltage = read(bus, motor, 62, 1) / 10
            print(f"ID {motor}  torque={torque}  raw={position:4}  supply={voltage:.1f} V")


if __name__ == "__main__":
    main()
