import flow_graph
import resistance_model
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

    def get_properties(self):
        pass


class AbstractPipe(Component):
    IN = 0
    OUT = 1

    def __init__(self):
        super(AbstractPipe, self).__init__()

        self.nodes[AbstractPipe.IN] = uuid.uuid4()
        self.nodes[AbstractPipe.OUT] = uuid.uuid4()

        self.component_flow_graph.add_node(self.nodes[Pipe.IN], pressure=None, external_volume_inflow=0)
        self.component_flow_graph.add_node(self.nodes[Pipe.OUT], pressure=None, external_volume_inflow=0)

    def get_edge(self):
        return self.nodes[AbstractPipe.IN], self.nodes[AbstractPipe.OUT]

    def get_results(self):
        return {"pressure_in": self.component_flow_graph.get_pressure(self.nodes[Pipe.IN]),
                "pressure_out": self.component_flow_graph.get_pressure(self.nodes[Pipe.OUT]),
                "volume_flow": self.component_flow_graph.get_volume_flow(self.get_edge())
                }


class Pipe(AbstractPipe):

    def __init__(self, length, diameter, roughness, pressure_loss_zeta):
        super(Pipe, self).__init__()
        self.length = length
        self.diameter = diameter
        self.roughness = roughness
        self.pressure_loss_zeta = pressure_loss_zeta
        self.resistance_model = resistance_model.HagenPoiseuilleModel(length, diameter, roughness,
                                                                      pressure_loss_zeta, fluid_density,
                                                                      fluid_dyn_viscosity)

        self.component_flow_graph.add_edge(self.nodes[Pipe.IN], self.nodes[Pipe.OUT], None, self.resistance_model)

    def get_properties(self):
        return {"name": self.__class__.__name__,
                "resistance_model": self.resistance_model.__class__.__name__,
                "length": self.length,
                "diameter": self.diameter,
                "roughness": self.roughness,
                "zeta": self.pressure_loss_zeta
                }


class FlowController(AbstractPipe):

    def __init__(self, desired_volume_flow):
        super(FlowController, self).__init__()
        self.desired_volume_flow = desired_volume_flow

        self.component_flow_graph.add_edge(self.nodes[FlowController.IN], self.nodes[FlowController.OUT],
                                           volume_flow=None,
                                           resistance_model=resistance_model.FlowControlModel(desired_volume_flow))

    def get_properties(self):
        return {"name": self.__class__.__name__,
                "desired_flow": self.desired_volume_flow}


class TJunction(Component):
    TIN = 2
    TOUT = 3
    TBRANCH = 4

    def __init__(self, diameter):
        super(TJunction, self).__init__()
        self.diameter = diameter

        self.nodes[TJunction.TIN] = uuid.uuid4()
        self.nodes[TJunction.TOUT] = uuid.uuid4()
        self.nodes[TJunction.TBRANCH] = uuid.uuid4()

        self.internal_node = uuid.uuid4()

        self.component_flow_graph.add_node(self.internal_node, pressure=None, external_volume_inflow=0)
        self.component_flow_graph.add_node(self.nodes[TJunction.TIN], pressure=None, external_volume_inflow=0)
        self.component_flow_graph.add_node(self.nodes[TJunction.TOUT], pressure=None, external_volume_inflow=0)
        self.component_flow_graph.add_node(self.nodes[TJunction.TBRANCH], pressure=None, external_volume_inflow=0)

        self.component_flow_graph.add_edge(self.nodes[TJunction.TIN], self.internal_node, None,
                                           resistance_model.TempTJunctionModel(self.diameter, 1, self.internal_node,
                                                                               fluid_density, fluid_dyn_viscosity))
        self.component_flow_graph.add_edge(self.internal_node, self.nodes[TJunction.TOUT], None,
                                           resistance_model.TempTJunctionModel(self.diameter, 1, self.internal_node,
                                                                               fluid_density, fluid_dyn_viscosity))
        self.component_flow_graph.add_edge(self.nodes[TJunction.TBRANCH], self.internal_node, None,
                                           resistance_model.TempTJunctionModel(self.diameter, 1, self.internal_node,
                                                                               fluid_density, fluid_dyn_viscosity))

    def get_properties(self):
        return {"name": self.__class__.__name__,
                "diameter": self.diameter}

    def get_results(self):
        return {"pressure_in": self.component_flow_graph.get_pressure(self.nodes[TJunction.TIN]),
                "pressure_out": self.component_flow_graph.get_pressure(self.nodes[TJunction.TOUT]),
                "pressure_branch": self.component_flow_graph.get_pressure(self.nodes[TJunction.TBRANCH]),
                "flow_in": self.component_flow_graph.get_volume_flow((self.nodes[TJunction.TIN], self.internal_node)),
                "flow_out": self.component_flow_graph.get_volume_flow((self.internal_node, self.nodes[TJunction.TOUT])),
                "flow_branch": self.component_flow_graph.get_volume_flow((self.nodes[TJunction.TBRANCH],
                                                                          self.internal_node))
                }
