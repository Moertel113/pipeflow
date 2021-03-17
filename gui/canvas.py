import tkinter as tk

from gui.canvas_components import FloatingComponent, OriginMarker, Pipe, ConnectTool

DEBUG = True


class NetworkCanvas(tk.Canvas):
    DEFAULT_SCALE = 1
    SCALE_STEP = .9

    def __init__(self, master):
        super().__init__(master)

        self.bind('<ButtonPress-1>', self.mouse_1)
        self.bind('<B1-Motion>', self.mouse_1_drag)
        self.bind("<MouseWheel>", self.wheel)
        self.bind("<Button-4>", self.zoom_in)
        self.bind("<Button-5>", self.zoom_out)
        self.bind("<Button-5>", self.zoom_out)
        self.bind("<Control-h>", self.reset_view)

        # self.bind("<Configure>", self.resize)
        self.focus_set()

        self.current_scale = 1

        self.dragging_component = None
        self.dragging_component_mark = None

        self.canvas_components = []
        self.edges = []

        self.connect_tool = ConnectTool(self)

        self.canvas_components.append(OriginMarker(self))

        self.canvas_components.append(Pipe(self, (0, 0)))

    def debug(self, event):
        # print(f"frame coords:{event.x}:{event.y}")
        print(f"canvas coords:{self.canvasx(event.x)}:{self.canvasy(event.y)}")

    def add_component(self, component_class, frame_x, frame_y):
        new_component = component_class(self, (0, 0))
        new_component.scale(self.current_scale)
        new_component.set_pos(self.canvasx(frame_x), self.canvasy(frame_y))
        self.canvas_components.append(new_component)

    def add_edge(self, edge):
        self.edges.append(edge)

    def resize(self, event):
        self.config(width=event.width, height=event.height)

    def mouse_1(self, event):
        # check for clicking an object
        for component in self.canvas_components[::-1]:
            if isinstance(component, FloatingComponent) and component.intersects(self.canvasx(event.x),
                                                                                 self.canvasy(event.y), 2):
                self.dragging_component = component
                self.dragging_component_mark = (self.canvasx(event.x), self.canvasy(event.y))
                return
        # the background is clicked, so prepare for scanning
        self.dragging_component = None
        self.scan_mark(event.x, event.y)

    def mouse_1_drag(self, event):
        if self.dragging_component:
            self.dragging_component.move_to(self.canvasx(event.x), self.canvasy(event.y))
            self.dragging_component_mark = (self.canvasx(event.x), self.canvasy(event.y))
        else:
            self.scan_dragto(event.x, event.y, gain=1)

    def zoom_in(self, event):
        x = self.canvasx(event.x)
        y = self.canvasy(event.y)

        self.current_scale *= self.SCALE_STEP

        self.scale('all', 0, 0, self.SCALE_STEP, self.SCALE_STEP)

    def zoom_out(self, event):
        x = self.canvasx(event.x)
        y = self.canvasy(event.y)

        self.current_scale /= self.SCALE_STEP

        self.scale('all', 0, 0, 1 / self.SCALE_STEP, 1 / self.SCALE_STEP)

    def wheel(self, event):
        # TODO implement macOS/Windows Zooming
        pass

    def reset_view(self, event):
        self.xview_moveto(0)
        self.yview_moveto(0)
        self.scale('all', 0, 0, self.DEFAULT_SCALE / self.current_scale, self.DEFAULT_SCALE / self.current_scale)
        self.current_scale = self.DEFAULT_SCALE
