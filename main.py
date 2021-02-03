import math
import scipy.optimize as optimize
import random
import string
import networkx as nx
import matplotlib.pyplot as plt
import scipy as sc


class FlowGraph:

    def __init__(self, fluid_density, fluid_kin_viscosity):
        self.fluid_density = fluid_density
        self.fluid_kin_viscosity = fluid_kin_viscosity

        self.graph = nx.DiGraph()

        self.unknowns = []
        self.solution = None

    def colbrook_white(self, lamb, reynold, roughness, diameter):
        return pow(lamb, -.5) + 2 * math.log10(1.51 / reynold / pow(lamb, .5) + roughness / 3.71 / diameter)

    def test_setup(self):
        # add nodes node 1 has a set p
        # ressure, node 2 and 3 are unknown
        self.graph.add_nodes_from([(0, {"pressure": [1e5], "ext": [1]}),
                                   (1, {"pressure": [None], "ext": [0]}),
                                   (2, {"pressure": [None], "ext": [None]}),
                                   (3, {"pressure": [None], "ext": [0]}),
                                   (4, {"pressure": [None], "ext": [None]})])

        # add two edges from 1 to 2 and 3 with different lengths
        self.graph.add_edges_from(
            [(0, 1,
              {"volume_flow": [None], "length": [1], "diameter": [1], "roughness": [0.001], "pressure_loss_zeta": [0]}),
             (1, 2, {"volume_flow": [None], "length": [50], "diameter": [1], "roughness": [0.001],
                     "pressure_loss_zeta": [0]}),
             (1, 3, {"volume_flow": [None], "length": [50], "diameter": [1], "roughness": [0.001],
                     "pressure_loss_zeta": [0]}),
             (3, 4, {"volume_flow": [None], "length": [50], "diameter": [1], "roughness": [0.001],
                     "pressure_loss_zeta": [0]})
             ])

    def debug_show_graph(self):
        labels = nx.get_node_attributes(self.graph, "pressure")
        pos = nx.spring_layout(self.graph)
        nx.draw(self.graph, pos=pos, labels=labels)
        edge_labels = nx.get_edge_attributes(self.graph, "volume_flow")
        nx.draw_networkx_edge_labels(self.graph, pos=pos, edge_labels=edge_labels)
        plt.show()

        print(f"Solution:{self.solution}")

    def gen_unknown_vector(self):

        for key in self.graph.nodes.keys():
            if self.graph.nodes[key]["ext"][0] is None:
                self.unknowns.append(self.graph.nodes[key]["ext"])

        for key in self.graph.edges.keys():
            if self.graph.edges[key]["volume_flow"][0] is None:
                self.unknowns.append(self.graph.edges[key]["volume_flow"])

    def calculate_hyd_r(self, edge):
        velocity = edge["volume_flow"][0] / (4 * math.pi * (.5 * edge["diameter"][0]) ** 2)

        reynold = (edge["diameter"][0] * velocity) / self.fluid_kin_viscosity

        lamb = optimize.newton(self.colbrook_white, 0.001,
                               args=(reynold, edge["roughness"][0], edge["diameter"][0] * 1000))

        hyd_r = (8 * self.fluid_density) / (math.pi ** 2 * edge["diameter"][0] ** 4) * (
                edge["pressure_loss_zeta"][0] + (lamb * edge["length"][0]) / edge["diameter"][0])
        return hyd_r

    def equation_system(self, vec):

        print(f"vec:{vec},unknowns:{self.unknowns}]")

        # set unknowns
        for i in range(len(vec)):
            self.unknowns[i][0] = vec[i]

        # eq contains the equation system
        eq = []

        for key in self.graph.nodes.keys():
            node = self.graph.nodes[key]
            out_edges = self.graph.out_edges(key)
            in_edges = self.graph.in_edges(key)

            # add conservation of volume equation for every node
            mass_eq = node["ext"][0] - sum([self.graph.edges[edge]["volume_flow"][0] for edge in out_edges]) + sum(
                [self.graph.edges[edge]["volume_flow"][0] for edge in in_edges])
            eq.append(mass_eq)

            # add flow quotient equation for every node
            v_in = node["ext"][0] + sum([self.graph.edges[edge]["volume_flow"][0] for edge in in_edges])
            hyd_r_sum = 0
            for key in out_edges:
                edge = self.graph.edges[key]
                # calc hyd_r
                hyd_r_sum += self.calculate_hyd_r(edge)

            for key in out_edges:
                edge = self.graph.edges[key]

                flow_eq = edge["volume_flow"][0] - v_in * self.calculate_hyd_r(edge) / hyd_r_sum
                eq.append(flow_eq)

        return eq

    def calculate_pressure_losses(self):
        # find root node
        root = None
        for key in self.graph.nodes.keys():
            if not self.graph.in_edges(key):
                root = key
                break

        # traverse through graph and calculate pressure losses
        stack = [e[1] for e in list(self.graph.out_edges(root))]
        while (stack):
            print(stack)
            v = stack.pop()
            e = list(self.graph.in_edges(v))[0]
            print(e)
            u = self.graph.nodes[e[0]]
            print(u)
            self.graph.nodes[v]["pressure"][0] = u["pressure"][0] - self.calculate_hyd_r(self.graph.edges[e]) * \
                                                 self.graph.edges[e]["volume_flow"][0] ** 2
            stack.extend([e[1] for e in list(self.graph.out_edges(v))])

    def solve(self):
        self.gen_unknown_vector()
        self.solution = sc.optimize.root(g.equation_system, [1] * len(self.unknowns), method="lm")
        self.calculate_pressure_losses()


if __name__ == "__main__":
    g = FlowGraph(1e3, 1e-3)
    g.test_setup()
    g.solve()

    g.debug_show_graph()
