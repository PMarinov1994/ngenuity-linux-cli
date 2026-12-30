import unittest
from unittest.mock import MagicMock, patch

from click.testing import CliRunner

from ngenuity_linux_cli import cli
from ngenuity_linux_cli import protocol as p
from ngenuity_linux_cli.device import NoReplyError, UniversalDevice
from ngenuity_linux_cli.devices import HASTE_2_S_RECEIVER

TABLE = bytes.fromhex("3302080f000700ff00000f000000ff1f00ffff003f0000ff000000ff00ff").ljust(
    64, bytes(1)
)
EVENTS = [bytes.fromhex(x) for x in ("fb08010f01", "fb08021f01", "fb08033f01", "fb08000701")]


class EventTests(unittest.TestCase):
    def test_watch_sequence(self) -> None:
        candidate = MagicMock()
        candidate.interface.product_id = HASTE_2_S_RECEIVER
        with (
            patch.object(cli, "selected_candidate", return_value=candidate),
            patch.object(cli, "open_dongle") as opened,
            patch.object(cli, "read_event_table", return_value=p.parse_dpi_table(TABLE)) as read,
        ):
            opened.return_value.__enter__.return_value.read.side_effect = [
                *EVENTS,
                KeyboardInterrupt,
            ]
            result = CliRunner().invoke(cli.main, ["watch"])
        self.assertEqual(result.exit_code, 0, result.output)
        self.assertEqual(read.call_count, 4)
        for stage, dpi in ((2, 800), (3, 1600), (4, 3200), (1, 400)):
            self.assertIn(f"DPI stage {stage}: {dpi} DPI", result.output)

    def test_true_high_byte(self) -> None:
        raw = TABLE[:11] + bytes([1]) + TABLE[12:]
        event = p.parse_event(EVENTS[0], read_dpi=lambda: p.parse_dpi_table(raw))
        self.assertEqual(event, p.DpiStageEvent(1, 13600))
        self.assertEqual(p.parse_event(EVENTS[0]), event)

    def test_missing_or_inconsistent(self) -> None:
        for raw in (
            None,
            TABLE[:10] + bytes([16]) + TABLE[11:],
            TABLE[:3] + bytes([13]) + TABLE[4:],
        ):
            event = p.parse_event(
                EVENTS[0], read_dpi=lambda: p.parse_dpi_table(raw) if raw else None
            )
            self.assertEqual(event, p.DpiStageEvent(1, None))
        self.assertIn("unavailable", cli.describe_event(p.DpiStageEvent(1, None)))

    def test_non_dpi(self) -> None:
        read = MagicMock()
        self.assertIsNone(p.parse_event(EVENTS[0][:4], read_dpi=read))
        self.assertEqual(p.parse_event(bytes.fromhex("fb0a01"), read_dpi=read), p.LinkEvent(True))
        read.assert_not_called()

    def test_timeout(self) -> None:
        with (
            patch.object(UniversalDevice, "open") as opened,
            patch("os.path.sameopenfile", return_value=True),
        ):
            reader = opened.return_value.__enter__.return_value
            reader.dpi_table.side_effect = NoReplyError("asleep")
            self.assertIsNone(cli.read_event_table(MagicMock()))
            opened.return_value.__exit__.assert_called_once()
