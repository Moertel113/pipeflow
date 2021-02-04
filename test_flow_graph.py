import unittest
import math
from flow_graph import FlowGraph


class MyTestCase(unittest.TestCase):

    def test_1(self):
        # minimal example
        g = FlowGraph(1e3, 1e-3)
        g.add_node(0, pressure=1, external_volume_inflow=None)
        g.add_node(1, pressure=0, external_volume_inflow=None)
        g.add_edge(0, 1, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.solve()
        self.assertAlmostEqual(g.get_graph().edges[(0, 1)]["volume_flow"][0], 0.061079161899846066)

    def test_2(self):
        # minimal example different length
        g = FlowGraph(1e3, 1e-3)
        g.add_node(0, pressure=1, external_volume_inflow=None)
        g.add_node(1, pressure=0, external_volume_inflow=None)
        g.add_edge(0, 1, volume_flow=None, length=10, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.solve()
        self.assertAlmostEqual(g.get_graph().edges[(0, 1)]["volume_flow"][0], 0.0082077327377784)

    def test_3(self):
        # two pipes in series
        g = FlowGraph(1e3, 1e-3)
        g.add_node(0, pressure=1, external_volume_inflow=None)
        g.add_node(1, pressure=None, external_volume_inflow=0)
        g.add_node(2, pressure=0, external_volume_inflow=None)
        g.add_edge(0, 1, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.add_edge(1, 2, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.solve()
        self.assertAlmostEqual(g.get_graph().edges[(0, 1)]["volume_flow"][0], 0.03571297952218517)
        self.assertAlmostEqual(g.get_graph().edges[(1, 2)]["volume_flow"][0], 0.03571297952218517)
        self.assertAlmostEqual(g.get_graph().nodes[1]["pressure"][0], 0.5)

    def test_4(self):
        # two pipes in parallel
        g = FlowGraph(1e3, 1e-3)
        g.add_node(0, pressure=1, external_volume_inflow=None)
        g.add_node(1, pressure=0, external_volume_inflow=None)
        g.add_node(2, pressure=0, external_volume_inflow=None)
        g.add_edge(0, 1, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.add_edge(0, 2, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.solve()
        self.assertAlmostEqual(g.get_graph().edges[(0, 1)]["volume_flow"][0], 0.061079161899846066)
        self.assertAlmostEqual(g.get_graph().edges[(0, 2)]["volume_flow"][0], 0.061079161899846066)

    def test_5(self):
        # parallel and serial pipes
        g = FlowGraph(1e3, 1e-3)
        g.add_node(0, pressure=1, external_volume_inflow=None)
        g.add_node(1, pressure=None, external_volume_inflow=0)
        g.add_node(2, pressure=0, external_volume_inflow=None)
        g.add_node(3, pressure=0, external_volume_inflow=None)
        g.add_edge(0, 1, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.add_edge(1, 2, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.add_edge(0, 3, volume_flow=None, length=1, diameter=1, roughness=0.001, pressure_loss_zeta=0)
        g.solve()
        self.assertAlmostEqual(g.get_graph().edges[(0, 1)]["volume_flow"][0], 0.03571297952218517)
        self.assertAlmostEqual(g.get_graph().edges[(1, 2)]["volume_flow"][0], 0.03571297952218517)
        self.assertAlmostEqual(g.get_graph().edges[(0, 3)]["volume_flow"][0], 0.061079161899846066)
        self.assertAlmostEqual(g.get_graph().nodes[1]["pressure"][0], 0.5)


if __name__ == '__main__':
    unittest.main()
