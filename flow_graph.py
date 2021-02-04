import math
import scipy.optimize as optimize
import networkx as nx
import matplotlib.pyplot as plt
import scipy as sc


class FlowGraph:

    def __init__(self, fluid_density, fluid_dyn_viscosity):
        """
        Constructor for a FlowGraph object
        :param fluid_density: density of fluid in kg per cubic meter
        :param fluid_dyn_viscosity: dynamic viscosity of fluid in Pascal seconds
        """
        self.fluid_density = fluid_density
        self.fluid_dyn_viscosity = fluid_dyn_viscosity

        self._graph = nx.DiGraph()

        self.unknowns = []
        self.solution = None

    def add_node(self, node_id, pressure, external_volume_inflow):
        """
        adds node to network
        :param node_id: int id of the node
        :param pressure: pressure at the node, None if unknown
        :param external_volume_inflow: external volume flow that flows into the network at this node, None if unknown
        :return: None
        """
        self._graph.add_node(node_id, pressure=[pressure], ext=[external_volume_inflow])

    def add_edge(self, from_node_id, to_node_id, volume_flow, length, diameter, roughness, pressure_loss_zeta):
        """
        adds edge to network
        :param from_node_id: id of node u, the start of the edge
        :param to_node_id: id of node v, the destination of the edge
        :param volume_flow: volume flow in the edge, None if unknown
        :param length: length of the edge
        :param diameter: diameter of the edge
        :param roughness: roughness of the edge
        :param pressure_loss_zeta: zeta value of the edges pressure loss
        :return: None
        """
        self._graph.add_edge(from_node_id, to_node_id, volume_flow=[volume_flow], length=[length], diameter=[diameter],
                             roughness=[roughness], pressure_loss_zeta=[pressure_loss_zeta])

    def debug_show_graph(self):
        """
        shows a networkx debug view of the graph
        :return: None
        """
        labels = nx.get_node_attributes(self._graph, "pressure")
        pos = nx.spring_layout(self._graph)
        nx.draw(self._graph, pos=pos, labels=labels)
        edge_labels = nx.get_edge_attributes(self._graph, "volume_flow")
        nx.draw_networkx_edge_labels(self._graph, pos=pos, edge_labels=edge_labels)
        plt.show()
        print(f"Solution:{self.solution}")

    def gen_unknown_vector(self):
        """
        searches for node and edge attributes that are None and adds them to the unknown vector for solving later
        :return: None
        """
        for key in self._graph.nodes.keys():
            if self._graph.nodes[key]["ext"][0] is None:
                self.unknowns.append(self._graph.nodes[key]["ext"])
            if self._graph.nodes[key]["pressure"][0] is None:
                self.unknowns.append(self._graph.nodes[key]["pressure"])

        for key in self._graph.edges.keys():
            if self._graph.edges[key]["volume_flow"][0] is None:
                self.unknowns.append(self._graph.edges[key]["volume_flow"])

    def colbrook_white(self, lamb, reynold, roughness, diameter):
        """
        recursive coolbrook white formula to calculate lambda
        :param lamb: friction factor
        :param reynold: reynolds number of the fluid
        :param roughness: roughness of the pipe
        :param diameter: diameter of the pipe
        :return:
        """
        return pow(lamb, -.5) + 2 * math.log10(1.51 / reynold / pow(lamb, .5) + roughness / 3.71 / diameter)

    def calculate_hyd_r(self, edge):
        """
        calculates the hydraulic resistance of an edge
        :param edge: edge of interest
        :return: hydraulic resistance
        """
        velocity = edge["volume_flow"][0] / (4 * math.pi * (.5 * edge["diameter"][0]) ** 2)

        reynold = abs((edge["diameter"][0] * velocity) / self.fluid_dyn_viscosity)

        # solve for lambda by optimizing coolbrook white
        lamb = optimize.newton(self.colbrook_white, 0.001,
                               args=(reynold, edge["roughness"][0], edge["diameter"][0] * 1000))

        hyd_r = (8 * self.fluid_density) / (math.pi ** 2 * edge["diameter"][0] ** 4) * (
                edge["pressure_loss_zeta"][0] + (lamb * edge["length"][0]) / edge["diameter"][0])
        return hyd_r

    def equation_system(self, vec):
        """
        creates an equation system based on the physical properties of the pipe network
        :param vec: guess for the solution vector
        :return: equation system
        """

        # set unknowns
        for i in range(len(vec)):
            self.unknowns[i][0] = vec[i]

        # eq contains the equation system
        eq = []

        # add conservation of mass equation for every node
        # in case of an incompressible flow the conservation of volume is true
        for key in self._graph.nodes.keys():
            node = self._graph.nodes[key]
            out_edges = self._graph.out_edges(key)
            in_edges = self._graph.in_edges(key)

            mass_eq = node["ext"][0] - sum([self._graph.edges[edge]["volume_flow"][0] for edge in out_edges]) + sum(
                [self._graph.edges[edge]["volume_flow"][0] for edge in in_edges])
            eq.append(mass_eq)

        # add volume flow pressure equations for every edge
        for key in self._graph.edges.keys():
            edge = self._graph.edges[key]
            u = self._graph.nodes[key[0]]
            v = self._graph.nodes[key[1]]

            flow_eq = u["pressure"][0] - v["pressure"][0] - self.calculate_hyd_r(edge) * edge["volume_flow"][0] ** 2
            eq.append(flow_eq)

        return eq

    def solve(self):
        """
        solves the equation system
        :return: None
        """
        self.gen_unknown_vector()
        self.solution = sc.optimize.root(self.equation_system, [1] * len(self.unknowns), method="lm")

    def get_graph(self):
        return self._graph
