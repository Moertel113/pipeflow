import unittest
from model import component


class MyTestCase(unittest.TestCase):
    def test_1(self):
        g = component.ComponentGraph(1, 1)

        a = component.ZetaPipe(g, 1, 1)

        self.assertEqual(3, len(g.find_unknowns()))
        print(g.find_unknowns())


if __name__ == '__main__':
    unittest.main()
