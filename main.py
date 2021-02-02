import math
import scipy.optimize as optimize
import random
import string
import networkx as nx
import matplotlib.pyplot as plt


class Node:

    def __init__(self, previous, next, length, diameter, density, viscosity_kin, roughness, pressure_loss_zeta):
        self.previous = previous
        self.next = next
        self.length = length
        self.volume_flow = self.previous.volume_flow if self.previous else None
        self.diameter = diameter
        self.density = density
        self.viscosity_kin = viscosity_kin
        self.roughness = roughness
        self.pressure_loss_zeta = pressure_loss_zeta

        self.velocity = None
        self.hyd_r = None
        self.p = None
        self.reynold = None
        self.lamb = None

        self.id = "".join([random.choice(string.ascii_letters + string.digits) for _ in range(8)])

    @staticmethod
    def new_start_node(volume_flow, pressure):
        n = Node(None, None, 0, 0, 0, 0, 0, 0)
        n.volume_flow = volume_flow
        n.p = pressure
        return n

    def colbrook_white(self, lamb, reynold, roughness, diameter):
        return pow(lamb, -.5) + 2 * math.log10(1.51 / reynold / pow(lamb, .5) + roughness / 3.71 / diameter)

    def calc(self):
        self.velocity = self.volume_flow / (4 * math.pi * (.5 * self.diameter) ** 2)

        self.reynold = (self.diameter * self.velocity) / self.viscosity_kin

        self.lamb = optimize.newton(self.colbrook_white, 0.001,
                                    args=(self.reynold, self.roughness, self.diameter * 1000))

        self.hyd_r = (8 * self.density) / (math.pi ** 2 * self.diameter ** 4) * (
                self.pressure_loss_zeta + (self.lamb * self.length) / self.diameter)

        self.p = self.previous.p - self.hyd_r * self.volume_flow ** 2

    def __str__(self):
        return f"p:{self.p}, v_flow:{self.volume_flow}, velocity:{self.velocity}, hyd_r:{self.hyd_r}"


class FlowGraph:

    def __init__(self, fluid_density, fluid_kin_viscosity):
        self.fluid_density = fluid_density
        self.fluid_kin_viscosity = fluid_kin_viscosity

        self.graph = nx.DiGraph()

    def test_setup(self):
        # add nodes node 1 has a set Pressure, node 2 and 3 are unknown
        self.graph.add_nodes_from([(0, {"pressure": 1e5, "ext": 1}),
                                   (1, {"pressure": None, "ext": None}),
                                   (2, {"pressure": None, "ext": None})])

        # add two edges from 1 to 2 and 3 with differen lengths
        self.graph.add_edges_from(
            [(0, 1, {"volume_flow": None, "length": 1, "diameter": 1, "roughness": 0.001, "pressure_loss_zeta": 0}),
             (0, 2, {"volume_flow": None, "length": 2, "diameter": 1, "roughness": 0.001, "pressure_loss_zeta": 0})])

    def find_unknowns(self):
        vec = []

        for attr in {"pressure", "ext"}:
            values = nx.get_node_attributes(self.graph, attr)
            print(values)
            for key, value in values.items():
                if value is None:
                    # set default value for solver
                    value = 1
                    vec.append(value)

        values = nx.get_node_attributes(self.graph, "volume_flow")
        for key, value in values.items():
            if value is None:
                # set default value for solver
                value = 1
                vec.append(value)

        return vec



    def debug_show_graph(self):
        labels = nx.get_node_attributes(self.graph, "pressure")
        nx.draw(self.graph, labels=labels)
        plt.show()


    def equations(self):
        eq  = []

        # conversation of mass
        for node in self.graph.nodes:
            mass_eq = node.


if __name__ == "__main__":
    g = FlowGraph(1e3, 1e-3)
    g.test_setup()
    print(g.find_unknowns())
    g.debug_show_graph()


    """
    s = Node.new_start_node(.1, 100000)
    s.p = 100000

    a = Node(s, None, 3, .3, 1000, 1e-3, 0.001, 0)
    s.next = a
    b = Node(a, None, 10, .4, 1000, 1e-3, 0.001, 0)
    a.next = b

    n = a
    while n:
        n.calc()
        print(n)
        n = n.next if n.next else None
    """
