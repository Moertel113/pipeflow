import tkinter as tk
import math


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

        self.canvas_components.append(OriginMarker(self))

        self.canvas_components.append(Pipe(self, (0, 0)))

    def add_component(self, floating_component):
        floating_component.scale(self.current_scale)
        self.canvas_components.append(floating_component)

    def draw(self):
        for component in self.canvas_components:
            component.draw()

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


class CanvasComponent:

    def __init__(self, canvas, pos):
        self.canvas = canvas
        self.pos = pos
        self.ids = []

        self.draw()

    def draw(self):
        pass

    def intersects(self, x, y, size):
        return bool(set(self.ids).intersection(self.canvas.find_overlapping(x - size, y - size, x + size, y + size)))


class FloatingComponent(CanvasComponent):
    pass

    def scale(self, factor):
        for id in self.ids:
            self.canvas.scale(id, self.pos[0], self.pos[1], factor, factor)

    def set_pos(self, x, y):
        for id in self.ids:
            self.canvas.move(id, x, y)
        self.pos = (x, y)

    def move_to(self, x, y):
        self.set_pos(x - self.canvas.dragging_component_mark[0], y - self.canvas.dragging_component_mark[1])


class OriginMarker(CanvasComponent):

    def __init__(self, canvas):
        super().__init__(canvas, (0, 0))

    def draw(self):
        self.ids.append(self.canvas.create_line(-10, 0, 10, 0))
        self.ids.append(self.canvas.create_line(0, -10, 0, 10))


class Pipe(FloatingComponent):

    def __init__(self, canvas, pos):
        super().__init__(canvas, pos)

    def draw(self):
        t = CoordTransform(self.pos, 1, 0)
        self.ids.append(
            self.canvas.create_polygon(*t.t(30, 20, 30, -20, -30, -20, -30, 20), fill="#fefefe", outline="#000000"))
        self.ids.append(self.canvas.create_line(*t.t(-20, 0, 20, 0), fill="#333333"))
        self.ids.append(self.canvas.create_line(*t.t(-20, 0, -15, +5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*t.t(-20, 0, -15, -5), fill="#333333"))

        def circle(x, y, r, **kwargs):
            return self.canvas.create_oval(x - r, y - r, x + r, y + r, **kwargs)

        self.ids.append(circle(*t.t(-30, 0), 3, fill="#992222"))
        self.ids.append(circle(*t.t(30, 0), 3, fill="#992222"))


class CoordTransform:

    def __init__(self, translation, scale, rotation):
        self.translation = translation
        self.scale = scale
        self.rotation = rotation

    def t(self, *args):
        transfomed_args = []
        for i in range(0, len(args), 2):
            x = args[i]
            y = args[i + 1]
            # x dimension
            transfomed_args.append(
                int(((x + self.translation[0]) * math.cos(self.rotation) - (y + self.translation[1]) * math.sin(
                    self.rotation)) * self.scale))
            # y dimension
            transfomed_args.append(int(
                ((x + self.translation[0]) * math.sin(self.rotation) + (y + self.translation[1]) * math.cos(
                    self.rotation)) * self.scale))
        return tuple(transfomed_args)
