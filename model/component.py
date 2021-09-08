import numpy as np

from model import flow_graph
from model import resistance_model
import uuid
import scipy.optimize


class ComponentGraph(flow_graph.FlowGraph):

    def __init__(self, fluid_density, fluid_dyn_viscosity):
        super().__init__(fluid_density, fluid_dyn_viscosity)
        self.components = set()

        self.flow_controller = []

    def connect(self, node_a, node_b):
        self.add_edge(node_a, node_b, flow_graph.UnknownVolumeFlowVar(), resistance_model.NoResistance({}))

        def set_knowns(node):
            for c in self.components:
                if isinstance(c, PressureSource):
                    if c.node == node:
                        return
            self.get_node_pressure(node).set_unknown()
            self.get_node_external_volume_inflow(node).set_value(0)

        for node in node_a, node_b:
            set_knowns(node)

    def disconnect(self, node_a, node_b):
        self.remove_edge(node_a, node_b)

        def set_knowns(node):
            for c in self.components:
                if isinstance(c, PressureSource):
                    if c.node == node:
                        return
            self.get_node_pressure(node).set_value(0)
            self.get_node_external_volume_inflow(node).set_unknown()

        for node in node_a, node_b:
            set_knowns(node)

    def add_flow_controller(self, flow_controller):
        self.flow_controller.append(flow_controller)

    def solve(self):

        controllers = self.flow_controller.copy()

        # reset zeta
        for c in controllers:
            c.set_property("zeta", 0)

        super().solve()

        def has_enough_flow(c):
            # the controller cant do anything, if the flow is to low
            actual_flow = self.get_volume_flow(c.get_edge()).get_value()
            desired_flow = c.properties["volume_flow"]
            return actual_flow > desired_flow

        # search for inoperable controllers
        to_remove = []
        for controller in self.flow_controller:
            if controller.get_edge() not in self.graph.edges:
                # skip if the controller is not on the graph anymore
                to_remove.append(controller)
            if not has_enough_flow(controller):
                # the controller cant do anything, if the flow is to low, even if zeta is 0
                to_remove.append(controller)

        # remove them
        for c in to_remove:
            controllers.remove(c)

        if controllers:
            solution = scipy.optimize.root(lambda zetas: self.equations(controllers, zetas), np.ones(len(controllers)),
                                           method="hybr", options={"xtol": 0.0001, "maxfev": 1000})

            # print(solution)

        print("done")

    def equations(self, controllers, zetas):
        eq = []
        for i in range(len(controllers)):
            c = controllers[i]
            c.set_property("zeta", zetas[i])
            super().solve()
            flow = self.get_volume_flow(c.get_edge()).get_value()
            desired_flow = c.properties["volume_flow"]
            eq.append(flow - desired_flow)
        return eq


class Component:

    def __init__(self, component_graph, properties):
        self.component_graph = component_graph
        self.component_graph.components.add(self)
        self.properties = properties
        self.properties["name"] = ""

        self.max_pressure_diff = 0

    def get_properties(self):
        return self.properties

    def set_property(self, property, value):
        self.properties[property] = value

    def get_type(self):
        return self.__class__.__name__

    def calculate_pressure_diff(self):
        pass


class AbstractPipe(Component):

    def __init__(self, component_graph, properties):
        super().__init__(component_graph, properties)

        self.inlet = uuid.uuid4()
        self.outlet = uuid.uuid4()

        self.component_graph.add_node(self.inlet, pressure=flow_graph.ZeroPressureVar(),
                                      external_volume_inflow=flow_graph.UnknownVolumeFlowVar())
        self.component_graph.add_node(self.outlet, pressure=flow_graph.ZeroPressureVar(),
                                      external_volume_inflow=flow_graph.UnknownVolumeFlowVar())

    def get_edge(self):
        return self.inlet, self.outlet

    def get_results(self):
        return {"pressure_in": self.component_graph.get_node_pressure(self.inlet),
                "pressure_out": self.component_graph.get_node_pressure(self.outlet),
                "volume_flow": self.component_graph.get_volume_flow(self.get_edge())
                }

    def calculate_pressure_diff(self):
        self.max_pressure_diff = self.component_graph.get_node_pressure(
            self.inlet).get_value() - self.component_graph.get_node_pressure(self.outlet).get_value()


class ZetaPipe(AbstractPipe):
    PROPERTIES = {"name", "zeta", "diameter"}

    def __init__(self, component_graph, zeta, diameter):
        self.properties = {"zeta": zeta, "diameter": diameter}
        super().__init__(component_graph, self.properties)
        self.resistance_model = resistance_model.ZetaModel(self.properties, fluid_density=component_graph.fluid_density)
        self.component_graph.add_edge(self.inlet, self.outlet, flow_graph.UnknownVolumeFlowVar(), self.resistance_model)


class SplineZetaPipe(AbstractPipe):
    PROPERTIES = {"name", "diameter", "reynold_spline_values", "zeta_spline_values"}

    def __init__(self, component_graph, diameter, reynold_values_array, zeta_values_array):
        self.properties = {"diameter": diameter, "reynold_spline_values": reynold_values_array,
                           "zeta_spline_values": zeta_values_array}
        super().__init__(component_graph, self.properties)

        self.resistance_model = resistance_model.SplineZetaModel(self.properties,
                                                                 fluid_density=component_graph.fluid_density,
                                                                 fluid_dyn_viscosity=component_graph.fluid_dyn_viscosity)
        self.component_graph.add_edge(self.inlet, self.outlet, flow_graph.UnknownVolumeFlowVar(), self.resistance_model)


class DarcyWeissbachPipe(AbstractPipe):
    PROPERTIES = {"name", "length", "diameter", "roughness"}

    def __init__(self, component_graph, length, diameter, roughness):
        self.properties = {"length": length,
                           "diameter": diameter,
                           "roughness": roughness}
        super().__init__(component_graph, self.properties)
        self.resistance_model = resistance_model.DarcyWeissbachModel(self.properties,
                                                                     component_graph.fluid_density,
                                                                     component_graph.fluid_dyn_viscosity)
        self.component_graph.add_edge(self.inlet, self.outlet, flow_graph.UnknownVolumeFlowVar(), self.resistance_model)


class FlowController(ZetaPipe):
    def __init__(self, component_graph, desired_volume_flow):
        super().__init__(component_graph, 0, 1)
        self.properties["volume_flow"] = desired_volume_flow
        self.component_graph.add_flow_controller(self)


"""class FlowController(AbstractPipe):
    PROPERTIES = {"name", "volume_flow", "r"}

    def __init__(self, component_graph, desired_volume_flow):
        self.properties = {"volume_flow": desired_volume_flow,
                           "r": 0}
        super().__init__(component_graph, self.properties)

        self.component_graph.add_flow_controller(self)

        self.component_graph.add_edge(self.inlet, self.outlet, volume_flow=flow_graph.UnknownVolumeFlowVar(),
                                      resistance_model=resistance_model.FlowControlModel(
                                          self.properties))"""


class PressureSource(Component):
    PROPERTIES = {"name", "pressure"}

    def __init__(self, component_graph, pressure_val):
        self.properties = {"pressure": flow_graph.PressureVar(pressure_val)}
        super().__init__(component_graph, self.properties)
        self.node = uuid.uuid4()
        self.component_graph.add_node(self.node, pressure=self.properties["pressure"],
                                      external_volume_inflow=flow_graph.UnknownVolumeFlowVar())

    def get_results(self):
        return {"volume_flow": self.component_graph.get_node_external_volume_inflow(self.node),
                "pressure": self.component_graph.get_node_pressure(self.node),
                }


class TeePipe(Component):
    PROPERTIES = {"name", "zeta_in", "zeta_out", "zeta_branch", "diameter_in", "diameter_out", "diameter_branch"}

    def __init__(self, component_graph):
        self.properties = {"zeta_in": 1, "zeta_out": 1, "zeta_branch": 1, "diameter_in": 1, "diameter_out": 1,
                           "diameter_branch": 1}
        super().__init__(component_graph, self.properties)

        self.inlet = uuid.uuid4()
        self.outlet = uuid.uuid4()
        self.branch = uuid.uuid4()

        self.__internal = uuid.uuid4()

        self.component_graph.add_node(self.__internal, pressure=flow_graph.UnknownPressureVar(),
                                      external_volume_inflow=flow_graph.VolumeFlowVar(0))
        self.component_graph.add_node(self.inlet, pressure=flow_graph.ZeroPressureVar(),
                                      external_volume_inflow=flow_graph.UnknownVolumeFlowVar())
        self.component_graph.add_node(self.outlet, pressure=flow_graph.ZeroPressureVar(),
                                      external_volume_inflow=flow_graph.UnknownVolumeFlowVar())
        self.component_graph.add_node(self.branch, pressure=flow_graph.ZeroPressureVar(),
                                      external_volume_inflow=flow_graph.UnknownVolumeFlowVar())

        self.component_graph.add_edge(self.inlet, self.__internal, flow_graph.UnknownVolumeFlowVar(),
                                      resistance_model.TempTJunctionModel(self.properties, "in",
                                                                          self.component_graph.fluid_density))
        self.component_graph.add_edge(self.__internal, self.outlet, flow_graph.UnknownVolumeFlowVar(),
                                      resistance_model.TempTJunctionModel(self.properties, "out",
                                                                          self.component_graph.fluid_density))
        self.component_graph.add_edge(self.branch, self.__internal, flow_graph.UnknownVolumeFlowVar(),
                                      resistance_model.TempTJunctionModel(self.properties, "branch",
                                                                          self.component_graph.fluid_density))

    def get_inlet_edge(self):
        return self.inlet, self.__internal

    def get_outlet_edge(self):
        return self.__internal, self.outlet

    def get_branch_edge(self):
        return self.branch, self.__internal

    def get_results(self):
        return {"pressure_in": self.component_graph.get_node_pressure(self.inlet),
                "pressure_out": self.component_graph.get_node_pressure(self.outlet),
                "pressure_branch": self.component_graph.get_node_pressure(self.branch),
                "flow_in": self.component_graph.get_volume_flow((self.inlet, self.__internal)),
                "flow_out": self.component_graph.get_volume_flow((self.__internal, self.outlet)),
                "flow_branch": self.component_graph.get_volume_flow((self.branch, self.__internal))
                }

    def calculate_pressure_diff(self):
        pressures = [self.component_graph.get_node_pressure(node).get_value() for node in
                     [self.inlet, self.outlet, self.branch]]
        self.max_pressure_diff = max(pressures) - min(pressures)
