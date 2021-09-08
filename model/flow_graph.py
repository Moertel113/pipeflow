import scipy.optimize as optimize
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import scipy as sc
import math


class Variable:
    def __init__(self, value, unit):
        self.unknown = False
        self.value = value
        self.unit = unit

    def get_value(self):
        return self.value

    def set_value(self, value):
        self.value = value

    def is_unknown(self):
        return self.unknown

    def set_unknown(self, unknown):
        self.unknown = unknown

    def get_unit(self):
        return self.unit

    def __str__(self):
        return f"{str(self.value)} {self.unit.symbol}"

    def __repr__(self):
        if self.unknown:
            return f"<Variable: unknown>"
        return f"<Variable: {str(self)}>"


class Unit:
    def __init__(self, quantity, symbol):
        self.quantity = quantity
        self.symbol = symbol

    def get_symbol(self):
        return self.symbol


class PressureVar(Variable):
    UNIT = Unit("pressure", "Pa")

    def __init__(self, value):
        super().__init__(value, self.UNIT)


class VolumeFlowVar(Variable):
    UNIT = Unit("volume_flow", "m^3/s")

    def __init__(self, value):
        super().__init__(value, self.UNIT)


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

        self.unknowns = dict()
        self.new_unknowns = []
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

        """
        for i in range(len(vec)):
            self.new_unknowns[i].set_value(vec[i])
        """
        # set unknowns
        for i in range(len(vec)):
            list(self.unknowns.values())[i][0] = vec[i]

        # eq contains the equation system
        eq = []

        # add conservation of mass equation for every node
        # in case of an incompressible flow the conservation of volume is true
        for node in self.graph.nodes.keys():
            out_edges = self.graph.out_edges(node)
            in_edges = self.graph.in_edges(node)

            mass_eq = self.get_node_external_volume_inflow(node) - sum(
                [self.get_volume_flow(edge) for edge in out_edges]) + sum(
                [self.get_volume_flow(edge) for edge in in_edges])
            eq.append(mass_eq)

        # add volume flow pressure equations for every edge
        for edge in self.graph.edges.keys():
            u, v = edge
            delta_p = self.get_node_pressure(u) - self.get_node_pressure(v)
            v = self.get_volume_flow(edge)

            flow_eq = delta_p - self.get_resistance_model(edge).calculate_r(delta_p, v) * v ** 2 * np.sign(v)
            eq.append(flow_eq)

        return eq

    def solve(self):
        """
        solves the equation system
        :return: None
        """
        try:
            self.solution = sc.optimize.root(self.equation_system, np.ones(len(self.unknowns)), method="lm")
        except TypeError as e:
            print(f"Can not solve equation system\n unknown variables: {len(self.unknowns)}")
            raise e

    def get_graph(self):
        return self.graph

    # node methods

    def __set_node_attribute(self, node_id, attribute, variable):
        """
        if variable.is_unknown():
            self.new_unknowns.append(variable)
        else:
            if variable in self.new_unknowns:
                self.new_unknowns.remove(variable)

        self.graph.nodes[node_id][attribute] = variable
        """
        # keep track of unknown values
        if variable is None:
            self.unknowns[id(self.graph.nodes[node_id][attribute])] = self.graph.nodes[node_id][attribute]
        else:
            if id(self.graph.nodes[node_id][attribute]) in self.unknowns:
                self.unknowns.pop(id(self.graph.nodes[node_id][attribute]))
        # add attribute
        self.graph.nodes[node_id][attribute][0] = variable

    def add_node(self, node_id, pressure, external_volume_inflow):
        """
        adds node to network
        :param node_id: int id of the node
        :param pressure: pressure at the node, None if unknown
        :param external_volume_inflow: external volume flow that flows into the network at this node, None if unknown
        :return: None
        """
        # add node
        self.graph.add_node(node_id, pressure=list([None]), ext=list([None]))
        # set attributes
        self.__set_node_attribute(node_id, "pressure", pressure)
        self.__set_node_attribute(node_id, "ext", external_volume_inflow)

    def remove_node(self, node_id):
        # remove from unknown vector
        for attribute in self.graph.nodes[node_id]:
            if id(self.graph.nodes[node_id][attribute]) in self.unknowns:
                self.unknowns.pop(id(self.graph.nodes[node_id][attribute]))
        # remove from graph
        self.graph.remove_node(node_id)

    def set_node_pressure(self, node_id, pressure):
        self.__set_node_attribute(node_id, "pressure", pressure)

    def get_node_pressure(self, node_id):
        return self.graph.nodes[node_id]["pressure"][0]

    def set_node_external_volume_inflow(self, node_id, external_volume_inflow):
        self.__set_node_attribute(node_id, "ext", external_volume_inflow)

    def get_node_external_volume_inflow(self, node_id):
        return self.graph.nodes[node_id]["ext"][0]

    # edge methods

    def __set_edge_attribute(self, from_node_id, to_node_id, attribute, value):
        # keep track of unknown values
        if value is None:
            self.unknowns[id(self.graph.edges[from_node_id, to_node_id][attribute])] = \
                self.graph.edges[from_node_id, to_node_id][attribute]
        else:
            if id(self.graph.edges[from_node_id, to_node_id][attribute]) in self.unknowns:
                self.unknowns.pop(id(self.graph.edges[from_node_id, to_node_id][attribute]))
        # add attribute
        self.graph.edges[from_node_id, to_node_id][attribute][0] = value

    def add_edge(self, from_node_id, to_node_id, volume_flow, resistance_model):
        """
        adds edge to network
        :param from_node_id: id of node u, the start of the edge
        :param to_node_id: id of node v, the destination of the edge
        :param volume_flow: volume flow in the edge, None if unknown
        :param resistance_model: reference to resistance model interface
        :return: Noneremove
        """
        self.graph.add_edge(from_node_id, to_node_id, volume_flow=list([None]), resistance_model=list([None]))

        self.__set_edge_attribute(from_node_id, to_node_id, "volume_flow", volume_flow)
        self.__set_edge_attribute(from_node_id, to_node_id, "resistance_model", resistance_model)

    def remove_edge(self, from_node_id, to_node_id):
        # remove from unknown vector
        for attribute in self.graph.edges[from_node_id, to_node_id]:
            if id(self.graph.edges[from_node_id, to_node_id][attribute]) in self.unknowns:
                self.unknowns.pop(id(self.graph.edges[from_node_id, to_node_id][attribute]))
        self.graph.remove_edge(from_node_id, to_node_id)

    def get_volume_flow(self, edge):
        return self.graph.edges[edge]["volume_flow"][0]

    def get_resistance_model(self, edge):
        return self.graph.edges[edge]["resistance_model"][0]
