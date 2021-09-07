import tkinter as tk

import gui.network_components
from gui.canvas_components import OriginMarker, ConnectTool
from model import component

DEBUG = True


class NetworkCanvas(tk.Canvas):
    SCALE_STEP = .9

    def __init__(self, master, **kwargs):
        super().__init__(master, kwargs)
        self.default_scale = master.scaling

        self.bind('<ButtonPress-1>', self.mouse_1)
        self.bind('<Shift-ButtonPress-1>', self.mouse_1_shift)
        self.bind('<B1-Motion>', self.mouse_1_drag)
        self.bind("<MouseWheel>", self.wheel)
        self.bind("<Button-4>", self.zoom_in)
        self.bind("<Button-5>", self.zoom_out)
        self.bind("<MouseWheel>", lambda e: self.zoom_out(e) if e.delta > 0 else self.zoom_in(e))
        self.bind("<Control-h>", self.on_reset_view)
        self.bind("<Control-plus>", self.zoom_in)
        self.bind("<Control-minus>", self.zoom_out)
        self.bind("<Control-a>", self.on_select_all)
        self.bind("<Delete>", self.on_delete)
        self.bind("<BackSpace>", self.on_delete)
        self.bind("<Enter>", self.on_enter)
        self.focus_set()

        self.lock_scanning = False

        self.current_scale = 1

        self.canvas_statics = []
        self.canvas_components = []

        self.connect_tool = ConnectTool(self)

        self.canvas_statics.append(OriginMarker(self))

        self.component_graph = component.ComponentGraph(1.2041, 1.825e-5)

    def add_component(self, component_class, frame_x, frame_y):
        new_component = component_class(self, (0, 0))
        new_component.scale(self.current_scale)
        new_component.set_pos(self.canvasx(frame_x), self.canvasy(frame_y))
        self.canvas_components.append(new_component)

    def add_component_instance(self, component_instance, frame_x, frame_y):
        new_component = component_instance
        new_component.scale(self.current_scale)
        new_component.set_pos(self.canvasx(frame_x), self.canvasy(frame_y))
        self.canvas_components.append(new_component)

    def add_edge(self, edge):
        self.canvas_components.append(edge)

    def resize(self, event):
        self.config(width=event.width, height=event.height)

    def mouse_1(self, event, shift=False):
        if not shift:
            for component in self.canvas_components:
                component.deselect()
                self.master.notify_selection(None)
        # check for clicking an object
        for component in self.canvas_components[::-1]:
            if component.intersects(self.canvasx(event.x), self.canvasy(event.y), size=2):
                component.select()
                self.master.notify_selection(component)
                self.lock_scanning = True
                return
        # the background is clicked, so prepare for scanning
        self.lock_scanning = False
        self.scan_mark(event.x, event.y)

    def mouse_1_shift(self, event):
        self.mouse_1(event, shift=True)

    def mouse_1_drag(self, event):
        if not self.lock_scanning:
            self.scan_dragto(event.x, event.y, gain=1)

    def scale_by(self, x, y, factor):
        """
        scale by a relative factor
        :param x: x coord of center of scaling
        :param y: y coord of center of scaling
        :param factor: relative factor
        """
        self.current_scale *= factor
        self.scale("all", x, y, factor, factor)

    def scale_to(self, x, y, factor):
        """
        scale to an absolute factor
        :param x: x coord of center of scaling
        :param y: y coord of center of scaling
        :param factor: factor
        """
        relative_factor = factor / self.current_scale
        self.scale_by(x, y, relative_factor)

    def zoom_in(self, event=None):
        x, y = 0, 0
        if event:
            x, y = self.canvasx(event.x), self.canvasy(event.y)
        self.scale_by(x, y, 1 / self.SCALE_STEP)

    def zoom_out(self, event=None):
        x, y = 0, 0
        if event:
            x, y = self.canvasx(event.x), self.canvasy(event.y)
        self.scale_by(x, y, self.SCALE_STEP)

    def wheel(self, event):
        # TODO implement macOS/Windows Zooming
        pass

    def on_delete(self, event=None):
        to_delete = set()
        for component in self.canvas_components:
            if component.selected:
                print(f"deleting {component}")
                to_delete.add(component)

        for component in to_delete:
            component.delete()

    def on_reset_view(self, event=None):
        self.reset_view()

    def on_enter(self, event):
        self.focus_set()

    def on_select_all(self, event=None):
        for component in self.canvas_components:
            component.select()

    def reset_view(self):
        self.scale_to(int(self.canvasx(self.winfo_width() / 2)),
                      int(self.canvasx(self.winfo_height() / 2)), self.default_scale)
        self.scan_mark(0, 0)
        self.scan_dragto(int(self.canvasx(self.winfo_width() / 2)), int(self.canvasy(self.winfo_height() / 2)), gain=1)

    def calculate(self):
        print("solving")
        self.component_graph.solve()

        # highlight components

        network_components = []
        for c in self.canvas_components:
            if isinstance(c, gui.network_components.NetworkComponent):
                network_components.append(c)
                c.component.calculate_pressure_diff()

        pressures = [c.get_max_pressure_diff() for c in network_components]

        for c in network_components:
            c.highlight_pressure_diff(min(pressures), max(pressures))
