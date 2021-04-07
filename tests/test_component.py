import unittest
from model import component as cp

fluid_density = 1.2041
fluid_dyn_viscosity = 1.825e-5


class TestComponentsZetaPipe(unittest.TestCase):

    def test_1(self):
        # test pipe
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        cg.set_node_pressure(a.inlet, 1)
        cg.solve()

        self.assertAlmostEqual(1.0122169395654614, cg.get_volume_flow(a.get_edge()))

    def test_2(self):
        # greater zeta pipe
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, zeta=1)
        b = cp.ZetaPipe(cg, zeta=2)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.set_node_pressure(b.inlet, 0.1)
        cg.solve()

        self.assertGreater(cg.get_volume_flow(a.get_edge()), cg.get_volume_flow(b.get_edge()))

    def test_3(self):
        # change zeta
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, zeta=1)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.solve()
        before = cg.get_volume_flow(a.get_edge())
        a.set_property("zeta", 2)
        cg.solve()
        after = cg.get_volume_flow(a.get_edge())

        self.assertGreater(before, after)

    def test_4(self):
        # reverse
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, zeta=1)
        b = cp.ZetaPipe(cg, zeta=1)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.set_node_pressure(b.inlet, -0.1)
        cg.solve()

        self.assertAlmostEqual(cg.get_volume_flow(a.get_edge()), -cg.get_volume_flow(b.get_edge()))


class TestComponentsHagenPoiseuillePipe(unittest.TestCase):

    def test_0(self):
        # check pressure declaration
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=0)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.solve()

        self.assertEqual((0.1, 0), (cg.get_node_pressure(a.inlet), cg.get_node_pressure(a.outlet)))

    def test_1(self):
        # default pipe
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=0)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.solve()

        self.assertAlmostEqual(2.188084599753305, cg.get_volume_flow(a.get_edge()))

    def test_2(self):
        # longer pipe
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=0)
        b = cp.HagenPoiseuillePipe(cg, length=2, diameter=1, roughness=0.001, zeta=0)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.set_node_pressure(b.inlet, 0.1)
        cg.solve()

        self.assertGreater(cg.get_volume_flow(a.get_edge()), cg.get_volume_flow(b.get_edge()))

    def test_3(self):
        # larger diameter pipe
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=0)
        b = cp.HagenPoiseuillePipe(cg, length=1, diameter=2, roughness=0.001, zeta=0)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.set_node_pressure(b.inlet, 0.1)
        cg.solve()

        self.assertLess(cg.get_volume_flow(a.get_edge()), cg.get_volume_flow(b.get_edge()))

    def test_4(self):
        # greater zeta pipe
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=0)
        b = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=1)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.set_node_pressure(b.inlet, 0.1)
        cg.solve()

        self.assertGreater(cg.get_volume_flow(a.get_edge()), cg.get_volume_flow(b.get_edge()))

    def test_5(self):
        # reverse
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=0)
        b = cp.HagenPoiseuillePipe(cg, length=1, diameter=1, roughness=0.001, zeta=0)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.set_node_pressure(b.outlet, 0.1)
        cg.solve()

        self.assertAlmostEqual(cg.get_volume_flow(a.get_edge()), -cg.get_volume_flow(b.get_edge()))


class TestComponentFlowController(unittest.TestCase):

    def test_1(self):
        # simple test
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.FlowController(cg, desired_volume_flow=1)
        cg.solve()

        self.assertAlmostEqual(1.00, cg.get_volume_flow(a.get_edge()), places=3)

    def test_2(self):
        # two pipes the FlowController decreases flow
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.FlowController(cg, desired_volume_flow=1)
        cg.connect(a.outlet, b.inlet)
        cg.set_node_pressure(a.inlet, 1)
        cg.solve()

        self.assertAlmostEqual(1.00, cg.get_volume_flow(a.get_edge()), places=3)

    def test_3(self):
        # two pipes the FlowController decreases flow
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.FlowController(cg, desired_volume_flow=0.5)
        cg.connect(a.outlet, b.inlet)
        cg.set_node_pressure(a.inlet, 1)
        cg.solve()

        self.assertAlmostEqual(0.5, cg.get_volume_flow(a.get_edge()), places=3)

    def test_4(self):
        # two pipes the FlowController can not increase flow
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 2)
        b = cp.FlowController(cg, desired_volume_flow=1)
        cg.connect(a.outlet, b.inlet)
        cg.set_node_pressure(a.inlet, 1)
        cg.solve()

        self.assertAlmostEqual(0.716, cg.get_volume_flow(a.get_edge()), places=3)


class TestComponentPump(unittest.TestCase):

    def test_1(self):
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.Pump(cg, 1)

        self.assertAlmostEqual(1.00, cg.get_node_pressure(a.node), places=3)

    def test_2(self):
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.Pump(cg, 0.1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.node, b.inlet)
        cg.solve()

        self.assertAlmostEqual(0.32, cg.get_volume_flow(b.get_edge()), places=3)


class TestComponentTJunction(unittest.TestCase):

    def test_1(self):
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.TJunction(cg)
        cg.set_node_pressure(a.inlet, 1)
        cg.solve()
        self.assertAlmostEqual(-cg.get_volume_flow(a.get_branch_edge()), cg.get_volume_flow(a.get_outlet_edge()))


class TestComponentCombinations(unittest.TestCase):

    def test_1(self):
        # connecting pipes
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.outlet, b.inlet)

        self.assertTrue((a.outlet, b.inlet) in cg.graph.edges)

    def test_2(self):
        # connecting pipes check border conditions pressure
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.outlet, b.inlet)

        self.assertEqual((None, None), (cg.get_node_pressure(a.outlet), cg.get_node_pressure(b.inlet)))

    def test_3(self):
        # connecting pipes check border conditions ext
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.outlet, b.inlet)

        self.assertEqual((0, 0),
                         (cg.get_node_external_volume_inflow(a.outlet), cg.get_node_external_volume_inflow(b.inlet)))

    def test_4(self):
        # disconnecting pipes
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.outlet, b.inlet)
        cg.disconnect(a.outlet, b.inlet)

        self.assertFalse((a.outlet, b.inlet) in cg.graph.edges)

    def test_5(self):
        # disconnecting pipes check border conditions pressure
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.outlet, b.inlet)
        cg.disconnect(a.outlet, b.inlet)

        self.assertEqual((0, 0), (cg.get_node_pressure(a.outlet), cg.get_node_pressure(b.inlet)))

    def test_6(self):
        # disconnecting pipes check border conditions ext
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.outlet, b.inlet)
        cg.disconnect(a.outlet, b.inlet)

        self.assertEqual((None, None),
                         (cg.get_node_external_volume_inflow(a.outlet), cg.get_node_external_volume_inflow(b.inlet)))

    def test_7(self):
        # test solve
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.Pump(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.node, b.inlet)
        cg.solve()

        self.assertAlmostEqual(1.012, cg.get_volume_flow(b.get_edge()), places=3)

    def test_8(self):
        # test multiple solves
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.Pump(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.node, b.inlet)
        cg.solve()
        cg.solve()

        self.assertAlmostEqual(1.012, cg.get_volume_flow(b.get_edge()), places=3)

    def test_9(self):
        # test multiple solves with changes
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.Pump(cg, 1)
        b = cp.ZetaPipe(cg, 1)
        cg.connect(a.node, b.inlet)
        cg.solve()
        c = cp.ZetaPipe(cg, 1)
        cg.connect(b.outlet, c.inlet)
        cg.solve()

        self.assertAlmostEqual(0.716, cg.get_volume_flow(b.get_edge()), places=3)

    def test_10(self):
        # two pipes not connected
        cg = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(cg, zeta=1)
        b = cp.ZetaPipe(cg, zeta=1)
        cg.set_node_pressure(a.inlet, 0.1)
        cg.set_node_pressure(b.inlet, 0.1)
        cg.solve()

        self.assertAlmostEqual(cg.get_volume_flow(a.get_edge()), cg.get_volume_flow(b.get_edge()))

    # two pipes in series
    # test pump with pipe in series
    # two pipes in parallel
    # parallel and series pipes
    # minimal test of volume controller
    # pipe and flow controller in series
    # pipe and flow controller in series but the desired volume flow is not achievable


if __name__ == '__main__':
    unittest.main()
