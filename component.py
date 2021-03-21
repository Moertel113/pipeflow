import flow_graph
import resistance_model
import uuid


class ComponentGraph(flow_graph.FlowGraph):

    def __init__(self, fluid_density, fluid_dyn_viscosity):
        super().__init__(fluid_density, fluid_dyn_viscosity)
        self.components = set()

    def connect(self, node_a, node_b):
        self.add_edge(node_a, node_b, None, resistance_model.NoResistance())

        def set_knowns(node):
            for c in self.components:
                if isinstance(c, Pump):
                    if c.node == node:
                        return
            self.set_node_pressure(node, None)
            self.set_node_external_volume_inflow(node, 0)

        for node in node_a, node_b:
            set_knowns(node)

    def disconnect(self, node_a, node_b):
        self.remove_edge(node_a, node_b)

        def set_knowns(node):
            for c in self.components:
                if isinstance(c, Pump):
                    if c.node == node:
                        return
            self.set_node_pressure(node, 0)
            self.set_node_external_volume_inflow(node, None)

        for node in node_a, node_b:
            set_knowns(node)


class Component:

    def __init__(self, component_graph):
        self.component_graph = component_graph
        self.component_graph.components.add(self)

    def get_properties(self):
        pass


class AbstractPipe(Component):

    def __init__(self, component_graph):
        super().__init__(component_graph)

        self.inlet = uuid.uuid4()
        self.outlet = uuid.uuid4()

        self.component_graph.add_node(self.inlet, pressure=0, external_volume_inflow=None)
        self.component_graph.add_node(self.outlet, pressure=0, external_volume_inflow=None)

    def get_edge(self):
        return self.inlet, self.outlet

    def get_results(self):
        return {"pressure_in": self.component_graph.get_node_pressure(self.inlet),
                "pressure_out": self.component_graph.get_node_pressure(self.outlet),
                "volume_flow": self.component_graph.get_volume_flow(self.get_edge())
                }


class ZetaPipe(AbstractPipe):

    def __init__(self, component_graph, zeta):
        super().__init__(component_graph)
        self.pressure_loss_zeta = zeta
        self.resistance_model = resistance_model.ZetaModel(zeta, component_graph.fluid_density)

        self.component_graph.add_edge(self.inlet, self.outlet, None, self.resistance_model)

    def get_properties(self):
        return {"name": self.__class__.__name__,
                "zeta": self.pressure_loss_zeta}


class HagenPoiseuillePipe(AbstractPipe):

    def __init__(self, component_graph, length, diameter, roughness, zeta):
        super().__init__(component_graph)
        self.length = length
        self.diameter = diameter
        self.roughness = roughness
        self.zeta = zeta
        self.resistance_model = resistance_model.HagenPoiseuilleModel(length, diameter, roughness,
                                                                      zeta, component_graph.fluid_density,
                                                                      component_graph.fluid_dyn_viscosity)

        self.component_graph.add_edge(self.inlet, self.outlet, None, self.resistance_model)

    def get_properties(self):
        return {"name": self.__class__.__name__,
                "resistance_model": self.resistance_model.__class__.__name__,
                "length": self.length,
                "diameter": self.diameter,
                "roughness": self.roughness,
                "zeta": self.zeta
                }


def get_properties(self):
    return {"name": self.__class__.__name__,
            "resistance_model": self.resistance_model.__class__.__name__,
            "length": self.length,
            "diameter": self.diameter,
            "roughness": self.roughness,
            "zeta": self.zeta
            }


class FlowController(AbstractPipe):

    def __init__(self, component_graph, desired_volume_flow):
        super().__init__(component_graph)
        self.desired_volume_flow = desired_volume_flow

        self.component_graph.add_edge(self.inlet, self.outlet, volume_flow=None,
                                      resistance_model=resistance_model.FlowControlModel(desired_volume_flow))

    def get_properties(self):
        return {"name": self.__class__.__name__,
                "desired_flow": self.desired_volume_flow}


class Pump(Component):

    def __init__(self, component_graph, pressure):
        super().__init__(component_graph)
        self.pressure = pressure

        self.node = uuid.uuid4()

        self.component_graph.add_node(self.node, pressure=self.pressure, external_volume_inflow=None)

    def get_properties(self):
        return {"name": self.__class__.__name__,
                "pressure": self.pressure}

    def get_results(self):
        return {"volume_flow": self.component_graph.get_node_external_volume_inflow(self.node),
                "pressure": self.component_graph.get_node_pressure(self.node)
                }


class TJunction(Component):

    def __init__(self, component_graph):
        super().__init__(component_graph)

        self.inlet = uuid.uuid4()
        self.outlet = uuid.uuid4()
        self.branch = uuid.uuid4()

        self.__internal = uuid.uuid4()

        self.component_graph.add_node(self.__internal, pressure=None, external_volume_inflow=0)
        self.component_graph.add_node(self.inlet, pressure=0, external_volume_inflow=None)
        self.component_graph.add_node(self.outlet, pressure=0, external_volume_inflow=None)
        self.component_graph.add_node(self.branch, pressure=0, external_volume_inflow=None)

        self.component_graph.add_edge(self.inlet, self.__internal, None,
                                      resistance_model.TempTJunctionModel(1, self.component_graph.fluid_density))
        self.component_graph.add_edge(self.__internal, self.outlet, None,
                                      resistance_model.TempTJunctionModel(1, self.component_graph.fluid_density))
        self.component_graph.add_edge(self.branch, self.__internal, None,
                                      resistance_model.TempTJunctionModel(1, self.component_graph.fluid_density))

    def get_inlet_edge(self):
        return self.inlet, self.__internal

    def get_outlet_edge(self):
        return self.__internal, self.outlet

    def get_branch_edge(self):
        return self.branch, self.__internal

    def get_properties(self):
        return {"name": self.__class__.__name__,
                }

    def get_results(self):
        return {"pressure_in": self.component_graph.get_node_pressure(self.inlet),
                "pressure_out": self.component_graph.get_node_pressure(self.outlet),
                "pressure_branch": self.component_graph.get_node_pressure(self.branch),
                "flow_in": self.component_graph.get_volume_flow((self.inlet, self.__internal)),
                "flow_out": self.component_graph.get_volume_flow((self.__internal, self.outlet)),
                "flow_branch": self.component_graph.get_volume_flow((self.branch, self.__internal))
                }
