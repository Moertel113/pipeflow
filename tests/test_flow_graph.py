import unittest
from src.pipeflow.model import flow_graph


class TestUnknownVector(unittest.TestCase):

    def test_1(self):
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=0, external_volume_inflow=0)
        self.assertEqual(0, len(g.unknowns))

    def test_2(self):
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=None, external_volume_inflow=None)
        self.assertEqual(2, len(g.unknowns))

    def test_3(self):
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=0, external_volume_inflow=None)
        self.assertEqual(1, len(g.unknowns))

    def test_4(self):
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=0, external_volume_inflow=0)
        g.add_node(2, pressure=0, external_volume_inflow=0)
        g.add_edge(1, 2, volume_flow=0, resistance_model="x")
        self.assertEqual(0, len(g.unknowns))

    def test_5(self):
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=0, external_volume_inflow=0)
        g.add_node(2, pressure=0, external_volume_inflow=0)
        g.add_edge(1, 2, volume_flow=None, resistance_model="x")
        self.assertEqual(1, len(g.unknowns))

    def test_6(self):
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=0, external_volume_inflow=0)
        g.add_node(2, pressure=0, external_volume_inflow=0)
        g.add_edge(1, 2, volume_flow=None, resistance_model="x")
        g.remove_edge(1, 2)
        self.assertEqual(0, len(g.unknowns))

    def test_7(self):
        # test set node
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=0, external_volume_inflow=0)
        g.set_node_pressure(1, None)
        self.assertEqual(1, len(g.unknowns))

    def test_8(self):
        # test set node
        g = flow_graph.FlowGraph(1, 1)
        g.add_node(1, pressure=None, external_volume_inflow=0)
        g.set_node_pressure(1, 0)
        self.assertEqual(0, len(g.unknowns))


if __name__ == '__main__':
    unittest.main()
