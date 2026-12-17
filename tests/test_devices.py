import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from ngenuity_linux_cli import devices


class DeviceDiscoveryTests(unittest.TestCase):
    def test_vendor_usage_pages(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name, descriptor, node in (
                ("0003:03F0:0F98.0001", b"\x06\x00\xff\xa1", "hidraw0"),
                ("0003:03F0:0B97.0002", b"\x06\x90\xff\xa1", "hidraw1"),
                ("0003:03F0:0B97.0003", b"\x05\x01\xa1", "hidraw2"),
                ("0003:1234:0B97.0004", b"\x06\x90\xff\xa1", "hidraw3"),
            ):
                device = root / name
                (device / "hidraw" / node).mkdir(parents=True)
                (device / "report_descriptor").write_bytes(descriptor)
                (device / "uevent").write_text(f"HID_NAME={name}\n")

            with patch.object(devices, "HID_DEVICES", root):
                interfaces = devices.list_interfaces()

        self.assertEqual(
            [(interface.path, interface.product_id) for interface in interfaces],
            [(Path("/dev/hidraw1"), 0x0B97), (Path("/dev/hidraw0"), 0x0F98)],
        )

    def test_wired_haste_2_product_id(self) -> None:
        model = devices.match_model({0x0B97}, devices.Category.MOUSE)
        self.assertEqual(model.key, "pulsefire-haste-2")
        self.assertFalse(model.tested)


if __name__ == "__main__":
    unittest.main()
