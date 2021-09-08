import unittest
from model import component as cp

fluid_density = 1.2041
fluid_dyn_viscosity = 1.825e-5


def get_p(g, node):
    return g.get_node_pressure(node).get_value()


def get_v(g, component):
    return g.get_volume_flow(component.get_edge()).get_value()


class TestComponentPressureSource(unittest.TestCase):

    def test_1(self):
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.PressureSource(g, 1)

        self.assertAlmostEqual(1.00, get_p(g, a.node), places=3)

    def test_2(self):
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.PressureSource(g, 0.1)
        b = cp.ZetaPipe(g, 1, 1)
        g.connect(a.node, b.inlet)
        g.solve()

        self.assertAlmostEqual(0.32, get_v(g, b), places=3)


def set_p(g, n, p):
    g.get_node_pressure(n).set_value(p)


class TestComponentsZetaPipe(unittest.TestCase):

    def test_1(self):
        # test pipe
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, 1)
        g.get_node_pressure(a.inlet).set_value(1)
        g.solve()

        self.assertAlmostEqual(1.0122169395654614, get_v(g, a))

    def test_2(self):
        # greater zeta pipe
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, zeta=1, diameter=1)
        b = cp.ZetaPipe(g, zeta=2, diameter=1)
        set_p(g, a.inlet, 0.1)
        set_p(g, b.inlet, 0.1)
        g.solve()

        self.assertGreater(get_v(g, a), get_v(g, b))

    def test_3(self):
        # change zeta
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, zeta=1, diameter=1)
        set_p(g, a.inlet, 0.1)
        g.solve()
        before = get_v(g, a)
        a.set_property("zeta", 2)
        g.solve()
        after = get_v(g, a)

        self.assertGreater(before, after)

    def test_4(self):
        # reverse
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, zeta=1, diameter=1)
        b = cp.ZetaPipe(g, zeta=1, diameter=1)
        set_p(g, a.inlet, 0.1)
        set_p(g, b.inlet, -0.1)
        g.solve()

        self.assertAlmostEqual(get_v(g, a), -get_v(g, b))


class TestComponentsHagenPoiseuillePipe(unittest.TestCase):

    def test_0(self):
        # check pressure declaration
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.DarcyWeissbachPipe(g, length=1, diameter=1, roughness=0.001)
        set_p(g, a.inlet, 0.1)
        g.solve()

        self.assertEqual((0.1, 0), (get_p(g, a.inlet), get_p(g, a.outlet)))

    def test_1(self):
        # default pipe
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.DarcyWeissbachPipe(g, length=1, diameter=1, roughness=0.001)
        set_p(g, a.inlet, 0.1)
        g.solve()

        self.assertAlmostEqual(2.1880845997533047, get_v(g, a))

    def test_2(self):
        # longer pipe
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.DarcyWeissbachPipe(g, length=1, diameter=1, roughness=0.001)
        b = cp.DarcyWeissbachPipe(g, length=2, diameter=1, roughness=0.001)
        set_p(g, a.inlet, 0.1)
        set_p(g, b.inlet, 0.1)
        g.solve()

        self.assertGreater(get_v(g, a), get_v(g, b))

    def test_3(self):
        # larger diameter pipe
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.DarcyWeissbachPipe(g, length=1, diameter=1, roughness=0.001)
        b = cp.DarcyWeissbachPipe(g, length=1, diameter=2, roughness=0.001)
        set_p(g, a.inlet, 0.1)
        set_p(g, b.inlet, 0.1)
        g.solve()

        self.assertLess(get_v(g, a), get_v(g, b))

    def test_5(self):
        # reverse
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.DarcyWeissbachPipe(g, length=1, diameter=1, roughness=0.001)
        b = cp.DarcyWeissbachPipe(g, length=1, diameter=1, roughness=0.001)
        set_p(g, a.inlet, 0.1)
        set_p(g, b.outlet, 0.1)
        g.solve()

        self.assertAlmostEqual(get_v(g, a), -get_v(g, b))


class TestComponentFlowController(unittest.TestCase):

    def test_2(self):
        # two pipes the FlowController decreases flow
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.FlowController(g, desired_volume_flow=1)
        g.connect(a.outlet, b.inlet)
        set_p(g, a.inlet, 1)
        g.solve()

        self.assertAlmostEqual(1.00, get_v(g, a), places=3)

    def test_3(self):
        # two pipes the FlowController decreases flow
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        p = cp.PressureSource(g, 1)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.FlowController(g, desired_volume_flow=0.1)
        g.connect(p.node, a.inlet)
        g.connect(a.outlet, b.inlet)
        g.solve()
        self.assertAlmostEqual(0.1, get_v(g, a), places=3)

    def test_4(self):
        # two pipes the FlowController decreases flow
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.FlowController(g, desired_volume_flow=0.2)
        g.connect(a.outlet, b.inlet)
        set_p(g, a.inlet, 1)
        g.solve()
        self.assertAlmostEqual(0.2, get_v(g, a), places=3)

    def test_5(self):
        # two pipes the FlowController can not increase flow
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 2, diameter=1)
        b = cp.FlowController(g, desired_volume_flow=1)
        g.connect(a.outlet, b.inlet)
        set_p(g, a.inlet, 1)
        g.solve()

        self.assertAlmostEqual(0.716, get_v(g, a), places=3)

    def test_6(self):
        # two controllers
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        p = cp.PressureSource(g, 1)
        t = cp.TeePipe(g)
        a = cp.FlowController(g, desired_volume_flow=1)
        b = cp.FlowController(g, desired_volume_flow=1)
        g.connect(p.node, t.inlet)
        g.connect(t.outlet, a.inlet)
        g.connect(t.branch, b.inlet)
        g.solve()

        self.assertAlmostEqual(0.4526, get_v(g, a), places=3)

    def test_7(self):
        # two controllers
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        p = cp.PressureSource(g, 1)
        t = cp.TeePipe(g)
        a = cp.FlowController(g, desired_volume_flow=.1)
        b = cp.FlowController(g, desired_volume_flow=.1)
        g.connect(p.node, t.inlet)
        g.connect(t.outlet, a.inlet)
        g.connect(t.branch, b.inlet)
        g.solve()

        self.assertAlmostEqual(0.1, get_v(g, a), places=3)

    def test_8(self):
        # two controllers
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        p = cp.PressureSource(g, 1)
        t = cp.TeePipe(g)
        a = cp.FlowController(g, desired_volume_flow=.1)
        b = cp.FlowController(g, desired_volume_flow=.1)
        g.connect(p.node, t.inlet)
        g.connect(t.outlet, a.inlet)
        g.connect(t.branch, b.inlet)
        g.solve()

        self.assertAlmostEqual(0.1, get_v(g, b), places=3)


class TestComponentTJunction(unittest.TestCase):

    def test_1(self):
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.TeePipe(g)
        set_p(g, a.inlet, 1)
        g.solve()
        self.assertAlmostEqual(-g.get_volume_flow(a.get_branch_edge()).get_value(),
                               g.get_volume_flow(a.get_outlet_edge()).get_value())


class TestComponentCombinations(unittest.TestCase):

    def test_1(self):
        # connecting pipes
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.outlet, b.inlet)

        self.assertTrue((a.outlet, b.inlet) in g.graph.edges)

    def test_2(self):
        # connecting pipes check border conditions pressure
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.outlet, b.inlet)

        self.assertEqual((True, True),
                         (g.get_node_pressure(a.outlet).is_unknown(), g.get_node_pressure(b.inlet).is_unknown()))

    def test_3(self):
        # connecting pipes check border conditions ext
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.outlet, b.inlet)

        self.assertEqual((0, 0),
                         (g.get_node_external_volume_inflow(a.outlet).get_value(),
                          g.get_node_external_volume_inflow(b.inlet).get_value()))

    def test_4(self):
        # disconnecting pipes
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.outlet, b.inlet)
        g.disconnect(a.outlet, b.inlet)

        self.assertFalse((a.outlet, b.inlet) in g.graph.edges)

    def test_5(self):
        # disconnecting pipes check border conditions pressure
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.outlet, b.inlet)
        g.disconnect(a.outlet, b.inlet)

        self.assertEqual((0, 0), (get_p(g, a.outlet), get_p(g, b.inlet)))

    def test_6(self):
        # disconnecting pipes check border conditions ext
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, 1, diameter=1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.outlet, b.inlet)
        g.disconnect(a.outlet, b.inlet)

        self.assertEqual((True, True),
                         (g.get_node_external_volume_inflow(a.outlet).is_unknown(),
                          g.get_node_external_volume_inflow(b.inlet).is_unknown()))

    def test_7(self):
        # test solve
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.PressureSource(g, 1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.node, b.inlet)
        g.solve()

        self.assertAlmostEqual(1.012, get_v(g, b), places=3)

    def test_8(self):
        # test multiple solves
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.PressureSource(g, 1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.node, b.inlet)
        g.solve()
        g.solve()

        self.assertAlmostEqual(1.012, get_v(g, b), places=3)

    def test_9(self):
        # test multiple solves with changes
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.PressureSource(g, 1)
        b = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(a.node, b.inlet)
        g.solve()
        c = cp.ZetaPipe(g, 1, diameter=1)
        g.connect(b.outlet, c.inlet)
        g.solve()

        self.assertAlmostEqual(0.716, get_v(g, b), places=3)

    def test_10(self):
        # two pipes not connected
        g = cp.ComponentGraph(fluid_density, fluid_dyn_viscosity)
        a = cp.ZetaPipe(g, zeta=1, diameter=1)
        b = cp.ZetaPipe(g, zeta=1, diameter=1)
        set_p(g, a.inlet, 0.1)
        set_p(g, b.inlet, 0.1)
        g.solve()

        self.assertAlmostEqual(get_v(g, a), get_v(g, b))

    # two pipes in series
    # test pump with pipe in series
    # two pipes in parallel
    # parallel and series pipes
    # minimal test of volume controller
    # pipe and flow controller in series
    # pipe and flow controller in series but the desired volume flow is not achievable


if __name__ == '__main__':
    unittest.main()
