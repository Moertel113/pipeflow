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

        self.graph = nx.DiGraph()

        self.unknowns = []
        self.solution = None

    def debug_show_graph(self):
        """
        shows a networkx debug view of the graph
        :return: None
        """
        labels = nx.get_node_attributes(self.graph, "pressure")
        pos = nx.spring_layout(self.graph)
        nx.draw(self.graph, pos=pos, labels=labels)
        edge_labels = nx.get_edge_attributes(self.graph, "volume_flow")
        nx.draw_networkx_edge_labels(self.graph, pos=pos, edge_labels=edge_labels)
        plt.show()
        print(f"Solution:{self.solution}")

    def gen_unknown_vector(self):
        """
        searches for node and edge attributes that are None and adds them to the unknown vector for solving later
        :return: None
        """
        for key in self.graph.nodes.keys():
            if self.graph.nodes[key]["ext"][0] is None:
                self.unknowns.append(self.graph.nodes[key]["ext"])
            if self.graph.nodes[key]["pressure"][0] is None:
                self.unknowns.append(self.graph.nodes[key]["pressure"])

        for key in self.graph.edges.keys():
            if self.graph.edges[key]["volume_flow"][0] is None:
                self.unknowns.append(self.graph.edges[key]["volume_flow"])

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
        for key in self.graph.nodes.keys():
            node = self.graph.nodes[key]
            out_edges = self.graph.out_edges(key)
            in_edges = self.graph.in_edges(key)

            mass_eq = node["ext"][0] - sum([self.graph.edges[edge]["volume_flow"][0] for edge in out_edges]) + sum(
                [self.graph.edges[edge]["volume_flow"][0] for edge in in_edges])
            eq.append(mass_eq)

        # add volume flow pressure equations for every edge
        for key in self.graph.edges.keys():
            edge = self.graph.edges[key]
            u = self.graph.nodes[key[0]]
            v = self.graph.nodes[key[1]]

            flow_eq = u["pressure"][0] - v["pressure"][0] - edge["resistance_model"].calculate_r(
                u["pressure"][0] - v["pressure"][0], edge["volume_flow"][0]) * edge["volume_flow"][0] ** 2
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
        return self.graph

    def add_node(self, node_id, pressure, external_volume_inflow):
        """
        adds node to network
        :param node_id: int id of the node
        :param pressure: pressure at the node, None if unknown
        :param external_volume_inflow: external volume flow that flows into the network at this node, None if unknown
        :return: None
        """
        self.graph.add_node(node_id, pressure=[pressure], ext=[external_volume_inflow])

    def remove_node(self, node_id):
        self.graph.remove_node(node_id)

    def set_node_pressure(self, node_id, pressure):
        self.graph.nodes[node_id]["pressure"][0] = pressure

    def get_node_pressure(self, node_id):
        return self.graph.nodes[node_id]["pressure"][0]

    def set_node_external_volume_inflow(self, node_id, external_volume_inflow):
        self.graph.nodes[node_id]["ext"][0] = external_volume_inflow

    def get_external_volume_inflow(self, node_id):
        return self.graph.nodes[node_id]["ext"][0]

    def add_edge(self, from_node_id, to_node_id, volume_flow, resistance_model):
        """
        adds edge to network
        :param from_node_id: id of node u, the start of the edge
        :param to_node_id: id of node v, the destination of the edge
        :param volume_flow: volume flow in the edge, None if unknown
        :param resistance_model: reference to resistance model interface
        :return: None
        """
        self.graph.add_edge(from_node_id, to_node_id, volume_flow=[volume_flow], resistance_model=resistance_model)

    def remove_edge(self, from_node_id, to_node_id):
        self.graph.remove_edge(from_node_id, to_node_id)

    def get_volume_flow(self, edge):
        return self.graph.edges[edge]["volume_flow"][0]
