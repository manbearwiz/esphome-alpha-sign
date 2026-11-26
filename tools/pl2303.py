"""Minimal userspace driver for Prolific PL2303 (HX/TA) USB-serial adapters, via pyusb.

Useful where no kernel/OS driver will run the chip, e.g. a PL2303TA on Windows 11
(Prolific's driver refuses it) passed into WSL2 (whose kernel has no pl2303 module).
The init sequence mirrors Linux drivers/usb/serial/pl2303.c for non-HXN chips.

Needs pyusb + libusb (Ubuntu: apt install python3-usb) and access to the USB device
node (run as root, or add a udev rule for 067b:2303).
"""

import struct
import time

import usb.core
import usb.util

VID, PID = 0x067B, 0x2303

VENDOR_REQ = 0x01
SET_LINE_CODING = 0x20
SET_CONTROL_LINE_STATE = 0x22
CTRL_OUT_CLASS = 0x21   # host->device, class, interface
CTRL_OUT_VENDOR = 0x40  # host->device, vendor, device
CTRL_IN_VENDOR = 0xC0   # device->host, vendor, device

PARITY = {"N": 0, "O": 1, "E": 2, "M": 3, "S": 4}
STOPBITS = {1: 0, 1.5: 1, 2: 2}


class PL2303:
    def __init__(self, baud=9600, bytesize=8, parity="N", stopbits=1, timeout_ms=200):
        self.timeout_ms = timeout_ms
        self.dev = usb.core.find(idVendor=VID, idProduct=PID)
        if self.dev is None:
            raise IOError("PL2303 (067b:2303) not found. Is it attached (usbipd attach --wsl)?")
        if self.dev.is_kernel_driver_active(0):
            self.dev.detach_kernel_driver(0)
        # Only configure if needed: re-sending SET_CONFIGURATION to a configured device
        # resets its data toggles, which can make it silently drop the next bulk packet.
        try:
            configured = self.dev.get_active_configuration() is not None
        except usb.core.USBError:
            configured = False
        if not configured:
            self.dev.set_configuration()
        usb.util.claim_interface(self.dev, 0)

        intf = self.dev.get_active_configuration()[(0, 0)]
        bulk = [e for e in intf if usb.util.endpoint_type(e.bmAttributes) == usb.util.ENDPOINT_TYPE_BULK]
        self.ep_out = next(e for e in bulk if usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_OUT)
        self.ep_in = next(e for e in bulk if usb.util.endpoint_direction(e.bEndpointAddress) == usb.util.ENDPOINT_IN)

        self._startup()
        self.configure(baud, bytesize, parity, stopbits)
        # Prime the line: the first packet after opening was sometimes lost. NULs are
        # harmless to Alpha signs (every packet starts with them for autobaud).
        self.write(b"\x00" * 16)
        time.sleep(0.1)

    # --- vendor register helpers (same as the Linux driver) ---
    def _vread(self, value):
        return self.dev.ctrl_transfer(CTRL_IN_VENDOR, VENDOR_REQ, value, 0, 1)

    def _vwrite(self, value, index):
        self.dev.ctrl_transfer(CTRL_OUT_VENDOR, VENDOR_REQ, value, index)

    def _startup(self):
        self._vread(0x8484); self._vwrite(0x0404, 0)
        self._vread(0x8484); self._vread(0x8383)
        self._vread(0x8484); self._vwrite(0x0404, 1)
        self._vread(0x8484); self._vread(0x8383)
        self._vwrite(0, 1)
        self._vwrite(1, 0)
        self._vwrite(2, 0x44)

    def configure(self, baud, bytesize, parity, stopbits):
        coding = struct.pack("<IBBB", baud, STOPBITS[stopbits], PARITY[parity], bytesize)
        self.dev.ctrl_transfer(CTRL_OUT_CLASS, SET_LINE_CODING, 0, 0, coding)
        self._vwrite(0, 0)  # no hardware flow control
        self.dev.ctrl_transfer(CTRL_OUT_CLASS, SET_CONTROL_LINE_STATE, 0x03, 0)  # DTR + RTS on

    def write(self, data):
        return self.ep_out.write(data, timeout=max(2000, self.timeout_ms))

    def flush(self):
        pass  # bulk writes complete synchronously

    def read(self, size=64):
        try:
            return bytes(self.ep_in.read(max(size, self.ep_in.wMaxPacketSize), timeout=self.timeout_ms))
        except usb.core.USBTimeoutError:
            return b""

    def close(self):
        usb.util.release_interface(self.dev, 0)
        usb.util.dispose_resources(self.dev)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
