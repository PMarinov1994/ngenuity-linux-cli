import unittest
from pathlib import Path
from unittest.mock import patch

from ngenuity_linux_cli import session
from ngenuity_linux_cli.devices import Interface


class SelectionTest(unittest.TestCase):
    def test_explicit_path_limits_probes(self) -> None:
        mouse = Interface(Path("/dev/hidraw10"), 0x0BB8, "Mouse")
        other = Interface(Path("/dev/hidraw14"), 0xFFFF, "Other")
        with (
            patch.object(session, "list_interfaces", return_value=[other, mouse]),
            patch.object(session, "identify") as identify,
        ):
            session.detect(None, str(mouse.path))
            identify.assert_called_once_with(mouse, None)
            self.assertEqual(session.detect(None, "/dev/hidraw999"), [])
            identify.assert_called_once_with(mouse, None)
