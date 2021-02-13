import flow_graph
import math
from scipy import optimize
import uuid
import networkx as nx

fluid_density = 1e3
fluid_dyn_viscosity = 1e-3


class ComponentGraph:

    def __init__(self):
        self.flow_graph = flow_graph.FlowGraph(fluid_density, fluid_dyn_viscosity)
        self.components = set()

    def add_component(self, component):
        self.components.add(component)
        self.flow_graph.graph = nx.compose(self.flow_graph.graph, component.component_flow_graph.graph)

    def remove_component(self):
        pass

    def merge_nodes(self, node_a, node_b):
        if node_a is node_b:
            raise IndexError("node a and node b should not be the same")

        self.flow_graph.graph = nx.contracted_nodes(self.flow_graph.graph, node_a, node_b)
        # update node ids in components
        for component in self.components:
            if node_b in component.nodes.values():
                kkey = None
                for key in component.nodes.keys():
                    kkey = key
                    if component.nodes[key] == node_b:
                        break
                component.nodes[kkey] = node_a

    def set_boundary_value(self, node_id, pressure, external_volume_inflow):
        self.flow_graph.set_node_pressure(node_id, pressure)
        self.flow_graph.set_node_external_volume_inflow(node_id, external_volume_inflow)

    def debug_show_graph(self):
        self.flow_graph.debug_show_graph()


class Component:

    def __init__(self):
        self.component_flow_graph = flow_graph.FlowGraph(fluid_density, fluid_dyn_viscosity)
        self.nodes = dict()


class Pipe(Component):
    IN = 0
    OUT = 1

    def __init__(self, length, diameter, roughness, pressure_loss_zeta):
        super(Pipe, self).__init__()

        self.nodes[Pipe.IN] = uuid.uuid4()
        self.nodes[Pipe.OUT] = uuid.uuid4()

        self.component_flow_graph.add_node(self.nodes[Pipe.IN], pressure=None, external_volume_inflow=0)
        self.component_flow_graph.add_node(self.nodes[Pipe.OUT], pressure=None, external_volume_inflow=0)

        self.component_flow_graph.add_edge(self.nodes[Pipe.IN], self.nodes[Pipe.OUT], None,
                                           HagenPoiseuilleModel(length, diameter, roughness, pressure_loss_zeta))

    def get_edge(self):
        return self.nodes[Pipe.IN], self.nodes[Pipe.OUT]


class ResistanceModelInterface:

    def calculate_r(self, volume_flow):
        pass


class HagenPoiseuilleModel(ResistanceModelInterface):

    def __init__(self, length, diameter, roughness, pressure_loss_zeta):
        self.length = length
        self.diameter = diameter
        self.roughness = roughness
        self.pressure_loss_zeta = pressure_loss_zeta

    def _colbrook_white(self, lamb, reynold, roughness, diameter):
        """
        recursive coolbrook white formula to calculate lambda
        :param lamb: friction factor
        :param reynold: reynolds number of the fluid
        :param roughness: roughness of the pipe
        :param diameter: diameter of the pipe
        :return:
        """
        return pow(lamb, -.5) + 2 * math.log10(1.51 / reynold / pow(lamb, .5) + roughness / 3.71 / diameter)

    def calculate_r(self, volume_flow):
        """
        calculates the hydraulic resistance of an edge
        :param volume_flow: volume_flow of edge
        :return: hydraulic resistance
        """
        velocity = volume_flow / (4 * math.pi * (.5 * self.diameter) ** 2)

        reynold = abs((self.diameter * velocity) / fluid_dyn_viscosity)

        # solve for lambda by optimizing coolbrook white
        lamb = optimize.newton(self._colbrook_white, 0.001,
                               args=(reynold, self.roughness, self.diameter * 1000))

        hyd_r = (8 * fluid_density) / (math.pi ** 2 * self.diameter ** 4) * (
                self.pressure_loss_zeta + (lamb * self.length) / self.diameter)
        return hyd_r
