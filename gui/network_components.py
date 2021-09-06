from gui.canvas_components import FloatingComponent, NodeHandle
from gui.helper import CoordTransform
from model import component

import numpy as np


class NetworkComponent(FloatingComponent):
    FILL_COLOR = "#f5f5f5"
    OUTLINE_COLOR = "#000000"

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, **kwargs)
        self.component = None
        self.nodes = dict()
        self.body = None

    def on_delete(self, event):
        print(f"delete:{self.selected} | {self}")
        if self.selected:
            self.delete()

    def delete(self):
        super().delete()
        for node in self.sub_components:
            if node.edge:
                node.edge.delete()

    def move_to(self, x, y):
        for sc in self.sub_components:
            sc.notify_movement()
        super().move_to(x, y)

    def get_properties(self):
        return self.component.get_properties()

    def get_results(self):
        return self.component.get_results()

    def get_type(self):
        return self.component.get_type()

    def set_property(self, property, value):
        self.component.set_property(property, value)

    def set_body_color(self, color):
        if self.body:
            self.canvas.itemconfig(self.body, fill=color)

    def get_max_pressure_diff(self):
        return self.component.max_pressure_diff

    def highlight_pressure_diff(self, min_max_pressure_diff, max_max_pressure_diff):

        my_pressure_diff = self.get_max_pressure_diff()

        def hex_to_rgb(hex):
            return [int(hex[i:i + 2], 16) for i in range(1, 6, 2)]

        def rgb_to_hex(rgb):
            return "#" + "".join([f"{int(c):02X}" for c in rgb])

        start_color = hex_to_rgb(self.FILL_COLOR)
        end_color = hex_to_rgb("#ff6666")

        my_color = [0, 0, 0]

        for i in range(3):
            my_color[i] = np.interp(my_pressure_diff, [min_max_pressure_diff, max_max_pressure_diff],
                                    [start_color[i], end_color[i]])

        hex_color = "#" + "".join([f"{int(c):02X}" for c in my_color])

        self.set_body_color(hex_color)


class OneNodeNetworkComponent(NetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.t = CoordTransform(position, 1, 0)
        self.body = self.canvas.create_polygon(*self.t.t(20, 20, 20, -20, -20, -20, -20, 20), fill=self.FILL_COLOR,
                                               outline=self.OUTLINE_COLOR)
        self.ids.append(self.body)

        self.set_bindings()

    def create_node_handles(self, component):
        self.add_subcomponent(NodeHandle(self.canvas, component.node, self.t.t(20, 0)))


class TwoNodeNetworkComponent(NetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.t = CoordTransform(position, 1, 0)
        self.body = self.canvas.create_polygon(*self.t.t(30, 20, 30, -20, -30, -20, -30, 20), fill=self.FILL_COLOR,
                                               outline=self.OUTLINE_COLOR)
        self.ids.append(self.body)

        self.set_bindings()

        # add arrow
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, 20, 0), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(20, 0, 15, +5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(20, 0, 15, -5), fill="#333333"))

    def create_node_handles(self, component):
        self.add_subcomponent(NodeHandle(self.canvas, component.inlet, self.t.t(-30, 0)))
        self.add_subcomponent(NodeHandle(self.canvas, component.outlet, self.t.t(30, 0)))


class ThreeNodeNetworkComponent(NetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.t = CoordTransform(position, 1, 0)
        self.body = self.canvas.create_polygon(
            *self.t.t(30, 20, 30, -20, -30, -20, -30, 20, -20, 20, -20, 30, 20, 30, 20, 20),
            fill=self.FILL_COLOR,
            outline=self.OUTLINE_COLOR)
        self.ids.append(self.body)

        self.set_bindings()

        # add arrows
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, 20, 0), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(20, 0, 15, +5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(20, 0, 15, -5), fill="#333333"))

        self.ids.append(self.canvas.create_line(*self.t.t(0, 20, 0, 5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(0, 5, -5, 10), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(0, 5, 5, 10), fill="#333333"))

    def create_node_handles(self, component):
        self.add_subcomponent(NodeHandle(self.canvas, component.outlet, self.t.t(30, 0)))
        self.add_subcomponent(NodeHandle(self.canvas, component.inlet, self.t.t(-30, 0)))
        self.add_subcomponent(NodeHandle(self.canvas, component.branch, self.t.t(0, 30)))


class ZetaPipe(TwoNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.component = component.ZetaPipe(canvas.component_graph, 1, 1)

        # draw zeta icon
        size = 12
        tt = CoordTransform((-size / 3 / 2, -17), 1, 0)
        self.ids.append(self.canvas.create_line(
            *self.t.t(*tt.t(0, -size / 6, size / 3 / 2, size / 6, size / 3, 0, 0, 0, 0, size, size / 3, size, size / 3,
                            size + size / 6)), smooth=True))

        self.create_node_handles(self.component)


class SplineZetaPipe(TwoNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.component = component.SplineZetaPipe(canvas.component_graph, 1,
                                                  [2.2000e+04, 6.9178e+04, 2.4773e+05, 4.2274e+05, 5.5000e+05],
                                                  [1.5972e+00, 1.3255e+00, 1.2471e+00, 1.2332e+00, 1.2738e+00])

        # draw zeta icon
        size = 12
        tt = CoordTransform((5, -17), 1, 0)
        self.ids.append(self.canvas.create_line(
            *self.t.t(*tt.t(0, -size / 6, size / 3 / 2, size / 6, size / 3, 0, 0, 0, 0, size, size / 3, size, size / 3,
                            size + size / 6)), smooth=True))

        # draw spline icon
        step = size / 4
        tt = CoordTransform((-10, -17), 1, 0)
        self.ids.append(self.canvas.create_line(
            *self.t.t(*tt.t(0, 4 * step, step, step, 2 * step, 3 * step, 4 * step, 0)), smooth=True))

        self.create_node_handles(self.component)


class DarcyWeissbachPipe(TwoNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.component = component.DarcyWeissbachPipe(canvas.component_graph, length=1, diameter=0.5, roughness=0.01)
        # draw DW icon
        char_h = 12
        char_w = char_h / 3
        tt = CoordTransform((-char_h / 3, -17), 1, 0)

        self.ids.append(self.canvas.create_line(*self.t.t(*tt.t(0, 0, 0, char_h))))
        self.ids.append(self.canvas.create_line(*self.t.t(*tt.t(
            0, 0, char_w, 0, char_w, char_h, 0, char_h)), smooth=True))
        tt.translate((2 * char_w, 0))
        self.ids.append(self.canvas.create_line(*self.t.t(*tt.t(
            0, 0, 0, char_h, char_w / 2, char_h / 2, char_w, char_h, char_w, 0))))

        self.create_node_handles(self.component)


class FlowController(TwoNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.component = component.FlowController(canvas.component_graph, 1)
        self.create_node_handles(self.component)

        # add symbol
        self.ids.append(self.canvas.create_oval(*self.t.t(-2, -2, 2, 2), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(-7, -10, 7, 10), fill="#333333"))

    def create_node_handles(self, component):
        # ovveride function to only allow one handle
        self.add_subcomponent(NodeHandle(self.canvas, component.inlet, self.t.t(-30, 0)))


class PressureSource(OneNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.component = component.PressureSource(canvas.component_graph, 1)
        # draw symbol
        size = 12
        tt = CoordTransform((-size / 2, -size / 2), 1, 0)
        self.ids.append(
            self.canvas.create_line(*self.t.t(*tt.t(size / 6, size / 2, 0, size, size / 3, size, size / 6, size / 2))))
        tt.translate((2 * size / 3, 0))
        self.ids.append(
            self.canvas.create_line(
                *self.t.t(*tt.t(0, size / 2, size / 3, size / 2, size / 3, 0, 0, 0, 0, size))))
        self.create_node_handles(self.component)


class TeePipe(ThreeNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.component = component.TJunction(canvas.component_graph)
        self.create_node_handles(self.component)
