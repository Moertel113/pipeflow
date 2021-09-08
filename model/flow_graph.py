import scipy.optimize as optimize
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import scipy as sc
import math


class Variable:
    def __init__(self, unit, unknown, value):
        self.unknown = unknown
        self.value = value
        self.unit = unit

    def get_value(self):
        return self.value

    def set_value(self, value, stay_unknown=False):
        if not stay_unknown:
            self.unknown = False
        self.value = value

    def is_unknown(self):
        return self.unknown

    def set_unknown(self):
        self.unknown = True

    def get_unit(self):
        return self.unit

    def __str__(self):
        s = f"{self.value:0.4f}" if self.value is not None else "N/A"
        return f"{s} {self.unit.symbol}"

    def __repr__(self):
        return f"<Variable: {str(self)}>"


class Unit:
    def __init__(self, quantity, symbol):
        self.quantity = quantity
        self.symbol = symbol

    def get_symbol(self):
        return self.symbol


class PressureVar(Variable):
    UNIT = Unit("pressure", "Pa")

    def __init__(self, value, unknown=False):
        super().__init__(self.UNIT, unknown, value)


class UnknownPressureVar(PressureVar):
    def __init__(self):
        super().__init__(None, unknown=True)


class ZeroPressureVar(PressureVar):
    def __init__(self):
        super().__init__(0)


class VolumeFlowVar(Variable):
    UNIT = Unit("volume_flow", "m^3/s")

    def __init__(self, value, unknown=False):
        super().__init__(self.UNIT, unknown, value)


class UnknownVolumeFlowVar(VolumeFlowVar):
    def __init__(self):
        super().__init__(None, unknown=True)


class ZeroVolumeFlowVar(VolumeFlowVar):
    def __init__(self):
        super().__init__(0)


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

    def debug_graph_vis(self):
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

        print(self.debug_graph_str())

    def debug_view_node(self, node_id):
        return f"Node {node_id}  attributes:  {','.join([f'{attribute}:{str(self.graph.nodes[node_id][attribute]):>25}' for attribute in self.graph.nodes[node_id]])}"

    def debug_view_edge(self, edge):
        return f"Edge {edge[0]}->{edge[1]}  attributes:  {','.join([f'{attribute}:{str(self.graph.edges[edge][attribute]):>25}' for attribute in self.graph.edges[edge]])}"

    def debug_graph_str(self):
        """
        creates a debug string with all information about the graph
        """
        return "\n".join([self.debug_view_node(node) for node in self.graph.nodes]) + "\n" + \
               "\n".join(self.debug_view_edge(edge) for edge in self.graph.edges)

    def equation_system(self, vec):
        """
        creates an equation system based on the physical properties of the pipe network
        :param vec: guess for the solution vector
        :return: equation system
        """

        # set unknown
        for i in range(len(vec)):
            self.unknowns[i].set_value(vec[i], stay_unknown=True)

        # eq contains the equation system
        eq = []

        # add conservation of mass equation for every node
        # in case of an incompressible flow the conservation of volume is true
        for node in self.graph.nodes.keys():
            out_edges = self.graph.out_edges(node)
            in_edges = self.graph.in_edges(node)

            mass_eq = self.get_node_external_volume_inflow(node).get_value() - sum(
                [self.get_volume_flow(edge).get_value() for edge in out_edges]) + sum(
                [self.get_volume_flow(edge).get_value() for edge in in_edges])
            eq.append(mass_eq)

        # add volume flow pressure equations for every edge
        for edge in self.graph.edges.keys():
            u, v = edge
            delta_p = self.get_node_pressure(u).get_value() - self.get_node_pressure(v).get_value()
            v = self.get_volume_flow(edge).get_value()

            flow_eq = delta_p - self.get_resistance_model(edge).calculate_r(delta_p, v) * v ** 2 * np.sign(v)
            eq.append(flow_eq)

        return eq

    def solve(self):
        """
        solves the equation system
        :return: None
        """
        # update unknonws
        self.unknowns = self.find_unknowns()
        try:
            self.solution = sc.optimize.root(self.equation_system, np.ones(len(self.unknowns)), method="lm")
        except TypeError as e:
            print(f"Can not solve equation system\n unknown variables: {len(self.unknowns)}")
            raise e

    def get_graph(self):
        return self.graph

    def find_unknowns(self):
        unknowns = []
        for node in self.graph.nodes:
            if self.get_node_pressure(node).is_unknown():
                unknowns.append(self.get_node_pressure(node))
            if self.get_node_external_volume_inflow(node).is_unknown():
                unknowns.append(self.get_node_external_volume_inflow(node))

        for edge in self.graph.edges:
            if self.get_volume_flow(edge).is_unknown():
                unknowns.append(self.get_volume_flow(edge))

        return unknowns

    # node methods
    def add_node(self, node_id, pressure, external_volume_inflow):
        """
        adds node to network
        :param node_id: int id of the node
        :param pressure: pressure at the node, None if unknown
        :param external_volume_inflow: external volume flow that flows into the network at this node, None if unknown
        :return: None
        """
        # add node
        self.graph.add_node(node_id, pressure=pressure, ext=external_volume_inflow)

    def remove_node(self, node_id):
        self.graph.remove_node(node_id)

    def get_node_pressure(self, node_id):
        return self.graph.nodes[node_id]["pressure"]

    def get_node_external_volume_inflow(self, node_id):
        return self.graph.nodes[node_id]["ext"]

    # edge methods

    def add_edge(self, from_node_id, to_node_id, volume_flow, resistance_model):
        """
        adds edge to network
        :param from_node_id: id of node u, the start of the edge
        :param to_node_id: id of node v, the destination of the edge
        :param volume_flow: volume flow in the edge, None if unknown
        :param resistance_model: reference to resistance model interface
        :return: Noneremove
        """
        self.graph.add_edge(from_node_id, to_node_id, volume_flow=volume_flow, resistance_model=resistance_model)

    def remove_edge(self, from_node_id, to_node_id):
        self.graph.remove_edge(from_node_id, to_node_id)

    def get_volume_flow(self, edge):
        return self.graph.edges[edge]["volume_flow"]

    def get_resistance_model(self, edge):
        return self.graph.edges[edge]["resistance_model"]
