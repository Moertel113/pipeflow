import unittest

import gui.component_parser
import model.component
from gui.component_parser import read_component


class TestComponentParser(unittest.TestCase):

    def test_component_key_unknown(self):
        with self.assertRaises(gui.component_parser.ComponentKeyError):
            component = read_component("test_components/component_key_unknown.yaml")

    def test_component_key_missing(self):
        with self.assertRaises(gui.component_parser.ComponentKeyError):
            component = read_component("test_components/component_key_missing.yaml")

    def test_zetapipe(self):
        component = read_component("test_components/zetapipe.yaml")
        self.assertEqual((model.component.ZetaPipe, {"name": "default ZetaPipe", "zeta": 1, "diameter": 1}), component)

    def test_zetapipe_key_unknown(self):
        with self.assertRaises(gui.component_parser.ComponentKeyError):
            component = read_component("test_components/zetapipe_key_unknown.yaml")

    def test_zetapipe_key_missing(self):
        with self.assertRaises(gui.component_parser.ComponentKeyError):
            component = read_component("test_components/zetapipe_key_missing.yaml")
