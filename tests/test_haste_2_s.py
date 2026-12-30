import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from ngenuity_linux_cli import devices, protocol


class ReceiverDiscoveryTest(unittest.TestCase):
    def test_haste_2_s_receiver(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            entries = []
            for index, (pid, prefix) in enumerate(
                [
                    ("0BB8", "05 01 09 02"),
                    ("0BB8", "05 01 09 80"),
                    ("0BB8", "06 90 ff 0a 00 ff a1 01"),
                    ("0BB8", "05 59 09 01"),
                    ("0F98", "06 00 ff"),
                    ("FFFF", "06 90 ff 0a 00 ff a1 01"),
                ]
            ):
                device = root / str(index)
                entry = MagicMock(spec=Path)
                entry.name = f"0003:03F0:{pid}.{index:04X}"
                entry.__truediv__.side_effect = device.__truediv__
                entry.__lt__.side_effect = lambda other, name=entry.name: name < other.name
                entries.append(entry)
                (device / "hidraw").mkdir(parents=True)
                (device / "hidraw" / f"hidraw{index}").touch()
                (device / "report_descriptor").write_bytes(bytes.fromhex(prefix))
                (device / "uevent").write_text("HID_NAME=HyperX\n")

            with patch.object(devices, "HID_DEVICES") as sysfs:
                sysfs.glob.return_value = entries
                found = devices.list_interfaces()

        self.assertEqual([item.path.name for item in found], ["hidraw2", "hidraw4"])
        models = [devices.match_model({item.product_id}, devices.Category.MOUSE) for item in found]
        self.assertEqual(
            [m.key for m in models], ["pulsefire-haste-2-s", "pulsefire-haste-2-wireless"]
        )

    def test_receiver_reports(self) -> None:
        sensor = protocol.parse_sensor(bytes.fromhex("37 02").ljust(64, b"\x00"))
        self.assertEqual(sensor.lift_off, protocol.LiftOff.LOW)
        reply = bytes.fromhex("43 03 01 00 00 00 01 ff 40 00 00 00 00 00 00 00 00 0b")
        self.assertEqual(
            protocol.parse_lighting(reply.ljust(64, b"\x00")).mode, protocol.LightingMode.SOLID
        )
        self.assertEqual(
            protocol.parse_brightness(bytes.fromhex("41 02 19").ljust(64, b"\x00")), 25
        )
        self.assertEqual(
            protocol.encode_brightness(10), bytes.fromhex("40 01 00 00 19").ljust(64, b"\x00")
        )
