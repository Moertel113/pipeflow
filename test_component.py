import unittest
import component as cp


class TestComponentGraph(unittest.TestCase):

    def test_1(self):
        # simple pipe
        cg = cp.ComponentGraph()
        a = cp.Pipe(1, 1, 0.001, 0)
        cg.add_component(a)
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(a.nodes[cp.Pipe.OUT], 0, None)
        cg.flow_graph.solve()

        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0],
                               0.061079161899846066)

    def test_2(self):
        # long pipe
        cg = cp.ComponentGraph()
        a = cp.Pipe(10, 1, 0.001, 0)
        cg.add_component(a)
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(a.nodes[cp.Pipe.OUT], 0, None)
        cg.flow_graph.solve()
        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0],
                               0.0082077327377784)

    def test_3(self):
        # two pipes in series
        cg = cp.ComponentGraph()
        a = cp.Pipe(1, 1, 0.001, 0)
        b = cp.Pipe(1, 1, 0.001, 0)
        cg.add_component(a)
        cg.add_component(b)
        cg.merge_nodes(a.nodes[cp.Pipe.OUT], b.nodes[cp.Pipe.IN])
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(b.nodes[cp.Pipe.OUT], 0, None)
        cg.flow_graph.solve()
        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0],
                               0.03571297952218517)
        self.assertAlmostEqual(cg.flow_graph.graph.edges[b.get_edge()]["volume_flow"][0],
                               0.03571297952218517)
        self.assertAlmostEqual(cg.flow_graph.graph.nodes[a.nodes[cp.Pipe.OUT]]["pressure"][0], 0.5)

    def test_4(self):
        # two pipes in parallel
        cg = cp.ComponentGraph()
        a = cp.Pipe(1, 1, 0.001, 0)
        b = cp.Pipe(1, 1, 0.001, 0)
        cg.add_component(a)
        cg.add_component(b)
        cg.merge_nodes(a.nodes[cp.Pipe.IN], b.nodes[cp.Pipe.IN])
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(a.nodes[cp.Pipe.OUT], 0, None)
        cg.set_boundary_value(b.nodes[cp.Pipe.OUT], 0, None)
        cg.flow_graph.solve()
        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0],
                               0.061079161899846066)
        self.assertAlmostEqual(cg.flow_graph.graph.edges[b.get_edge()]["volume_flow"][0],
                               0.061079161899846066)

    def test_5(self):
        # parallel and series pipes
        cg = cp.ComponentGraph()
        a = cp.Pipe(1, 1, 0.001, 0)
        b = cp.Pipe(1, 1, 0.001, 0)
        c = cp.Pipe(1, 1, 0.001, 0)
        cg.add_component(a)
        cg.add_component(b)
        cg.add_component(c)
        cg.merge_nodes(a.nodes[cp.Pipe.IN], b.nodes[cp.Pipe.IN])
        cg.merge_nodes(b.nodes[cp.Pipe.OUT], c.nodes[cp.Pipe.IN])
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(a.nodes[cp.Pipe.OUT], 0, None)
        cg.set_boundary_value(c.nodes[cp.Pipe.OUT], 0, None)
        cg.flow_graph.solve()
        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0], 0.061079161899846066)
        self.assertAlmostEqual(cg.flow_graph.graph.edges[b.get_edge()]["volume_flow"][0], 0.03571297952218517)
        self.assertAlmostEqual(cg.flow_graph.graph.edges[c.get_edge()]["volume_flow"][0], 0.03571297952218517)

    def test_6(self):
        # minimal test of volume controller
        cg = cp.ComponentGraph()
        a = cp.FlowController(1)
        cg.add_component(a)
        cg.set_boundary_value(a.nodes[cp.FlowController.IN], 1, None)
        cg.set_boundary_value(a.nodes[cp.FlowController.OUT], 0, None)
        cg.flow_graph.solve()
        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0], 1.0)

    def test_7(self):
        # pipe and flow controller in series
        cg = cp.ComponentGraph()
        a = cp.Pipe(1, 1, 0.001, 0)
        b = cp.FlowController(0.01)
        cg.add_component(a)
        cg.add_component(b)
        cg.merge_nodes(a.nodes[cp.Pipe.OUT], b.nodes[cp.Pipe.IN])
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(b.nodes[cp.FlowController.OUT], 0, None)
        cg.flow_graph.solve()
        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0],
                               0.01)
        self.assertAlmostEqual(cg.flow_graph.graph.edges[b.get_edge()]["volume_flow"][0],
                               0.01)
        self.assertAlmostEqual(cg.flow_graph.graph.nodes[a.nodes[cp.Pipe.OUT]]["pressure"][0], 0.8794681527142193)

    def test_8(self):
        # pipe and flow controller in series but the desired volume flow is not achievable
        cg = cp.ComponentGraph()
        a = cp.Pipe(1, 1, 0.001, 0)
        b = cp.FlowController(1)
        cg.add_component(a)
        cg.add_component(b)
        cg.merge_nodes(a.nodes[cp.Pipe.OUT], b.nodes[cp.Pipe.IN])
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(b.nodes[cp.FlowController.OUT], 0, None)
        cg.flow_graph.solve()
        self.assertAlmostEqual(cg.flow_graph.graph.edges[a.get_edge()]["volume_flow"][0],
                               0.061079161899846066)
        self.assertAlmostEqual(cg.flow_graph.graph.edges[b.get_edge()]["volume_flow"][0],
                               0.061079161899846066)
        self.assertAlmostEqual(cg.flow_graph.graph.nodes[a.nodes[cp.Pipe.OUT]]["pressure"][0], 0.0)


class TestComponentMethods(unittest.TestCase):

    def test_1(self):
        # test get_properties function
        c = cp.Pipe(1, 1, 0.001, 0)
        self.assertEqual(c.get_properties(),
                         {'name': 'Pipe', 'resistance_model': 'HagenPoiseuilleModel', 'length': 1, 'diameter': 1,
                          'roughness': 0.001, 'zeta': 0})

    def test_2(self):
        # test get_properties function
        c = cp.FlowController(1)
        self.assertEqual(c.get_properties(), {'desired_flow': 1, 'name': 'FlowController'})

    def test_3(self):
        # test get_properties function
        c = cp.TJunction(1)
        self.assertEqual(c.get_properties(), {'diameter': 1, 'name': 'TJunction'})

    def test_4(self):
        # test get_results function
        cg = cp.ComponentGraph()
        a = cp.Pipe(1, 1, 0.001, 0)
        cg.add_component(a)
        cg.set_boundary_value(a.nodes[cp.Pipe.IN], 1, None)
        cg.set_boundary_value(a.nodes[cp.Pipe.OUT], 0, None)
        cg.flow_graph.solve()

        self.assertEqual(a.get_results(),
                         {'pressure_in': 1, 'pressure_out': 0, 'volume_flow': 0.061079161899846066})

    if __name__ == '__main__':
        unittest.main()
