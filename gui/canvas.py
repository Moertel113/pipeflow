import tkinter as tk

from gui.canvas_components import OriginMarker, ConnectTool

DEBUG = True


class NetworkCanvas(tk.Canvas):
    DEFAULT_SCALE = 1
    SCALE_STEP = .9

    def __init__(self, master):
        super().__init__(master)

        self.bind('<ButtonPress-1>', self.mouse_1)
        self.bind('<Shift-ButtonPress-1>', self.mouse_1_shift)
        self.bind('<B1-Motion>', self.mouse_1_drag)
        self.bind("<MouseWheel>", self.wheel)
        self.bind("<Button-4>", self.zoom_in)
        self.bind("<Button-5>", self.zoom_out)
        self.bind("<Button-5>", self.zoom_out)
        self.bind("<Control-h>", self.reset_view)
        self.bind("<Delete>", self.on_delete)
        self.bind("<BackSpace>", self.on_delete)

        # self.bind("<Configure>", self.resize)
        self.focus_set()

        self.lock_scanning = False

        self.current_scale = 1

        self.canvas_statics = []
        self.canvas_components = []

        self.connect_tool = ConnectTool(self)

        self.canvas_statics.append(OriginMarker(self))

    def add_component(self, component_class, frame_x, frame_y):
        new_component = component_class(self, (0, 0))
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
        # check for clicking an object
        for component in self.canvas_components[::-1]:
            if component.intersects(self.canvasx(event.x), self.canvasy(event.y), size=2):
                component.select()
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

    def zoom_in(self, event):
        x = self.canvasx(event.x)
        y = self.canvasy(event.y)

        self.current_scale *= self.SCALE_STEP

        self.scale('all', x, y, self.SCALE_STEP, self.SCALE_STEP)

    def zoom_out(self, event):
        x = self.canvasx(event.x)
        y = self.canvasy(event.y)

        self.current_scale /= self.SCALE_STEP

        self.scale('all', x, y, 1 / self.SCALE_STEP, 1 / self.SCALE_STEP)

    def wheel(self, event):
        # TODO implement macOS/Windows Zooming
        pass

    def reset_view(self, event):
        self.xview_moveto(0)
        self.yview_moveto(0)
        self.scale('all', 0, 0, self.DEFAULT_SCALE / self.current_scale, self.DEFAULT_SCALE / self.current_scale)
        self.current_scale = self.DEFAULT_SCALE

    def on_delete(self, event):
        to_delete = set()
        for component in self.canvas_components:
            if component.selected:
                print(f"deleting {component}")
                to_delete.add(component)

        for component in to_delete:
            component.delete()
