from gui.helper import CoordTransform


class CanvasComponent:

    def __init__(self, canvas):
        self.canvas = canvas
        self.ids = []

    def intersects(self, x, y, size=0):
        return bool(set(self.ids).intersection(self.canvas.find_overlapping(x - size, y - size, x + size, y + size)))

    def get_ids(self):
        return self.ids

    def delete(self):
        for id in self.ids:
            self.canvas.delete(id)
        self.canvas.canvas_components.remove(self)

    def highlight(self):
        for id in self.ids:
            self.canvas.itemconfigure(id, width=2)

    def dehighlight(self):
        for id in self.ids:
            self.canvas.itemconfigure(id, width=1)

    def get_bbox(self):
        return self.canvas.bbox(*tuple(self.ids))

    def get_dimensions(self):
        bbox = self.get_bbox()
        return (bbox[2] - bbox[0], bbox[3] - bbox[1])

    def get_pos(self):
        bbox = self.get_bbox()
        return (bbox[2] - bbox[0]) / 2 + bbox[0], (bbox[3] - bbox[1]) / 2 + bbox[1]


class SelectableComponent(CanvasComponent):

    def __init__(self, canvas):
        super().__init__(canvas)
        self.selected = False

    def select(self):
        if not self.selected:
            self.highlight()
            self.selected = True

    def deselect(self):
        if self.selected:
            self.dehighlight()
            self.selected = False


class FloatingComponent(SelectableComponent):

    def __init__(self, canvas, disable=False):
        super().__init__(canvas)
        self.sub_components = []
        self.disable = disable

        self.grab_mark = None
        self.selected = False

    def set_bindings(self):
        if self.disable:
            return
        for id in self.ids:
            self.canvas.tag_bind(id, "<ButtonPress-1>", self.grab)
            self.canvas.tag_bind(id, "<B1-Motion>", self.drag)

    def grab(self, event):
        self.grab_mark = (self.canvas.canvasx(event.x), self.canvas.canvasy(event.y))

    def drag(self, event):
        self.move_to(self.canvas.canvasx(event.x), self.canvas.canvasy(event.y))
        self.grab_mark = (self.canvas.canvasx(event.x), self.canvas.canvasy(event.y))

    def scale(self, factor, position=(0, 0)):
        for id in self.ids:
            self.canvas.scale(id, position[0], position[1], factor, factor)

    def set_pos(self, x, y):
        for id in self.ids:
            self.canvas.move(id, x, y)

    def move_to(self, x, y):
        if self.grab_mark:
            self.set_pos(x - self.grab_mark[0], y - self.grab_mark[1])

    def add_subcomponent(self, component):
        self.ids += component.ids
        self.sub_components.append(component)


class NetworkComponent(FloatingComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, **kwargs)
        self.properties = dict()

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


class NodeHandle(FloatingComponent):

    def __init__(self, canvas, pos):
        super().__init__(canvas, pos)
        self.edge = None

        def circle(x, y, r, **kwargs):
            return self.canvas.create_oval(x - r, y - r, x + r, y + r, **kwargs)

        c = circle(pos[0], pos[1], 3, fill="#992222", activefill="#ef0000")
        self.canvas.tag_bind(c, "<Button-1>", self.on_click)
        self.ids.append(c)

    def on_click(self, event):
        self.canvas.connect_tool.toggle(self)

    def set_edge(self, edge):
        self.edge = edge

    def notify_movement(self):
        if self.edge:
            self.edge.notify_movement()


class TwoNodeNetworkComponent(NetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.t = CoordTransform(position, 1, 0)
        self.ids.append(self.canvas.create_polygon(*self.t.t(30, 20, 30, -20, -30, -20, -30, 20), fill="#f5f5f5",
                                                   outline="#000000"))

        self.set_bindings()

        self.add_subcomponent(NodeHandle(canvas, self.t.t(-30, 0)))
        self.add_subcomponent(NodeHandle(canvas, self.t.t(30, 0)))


class Pipe(TwoNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        # add arrow
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, 20, 0), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, -15, +5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, -15, -5), fill="#333333"))


class ThreeNodeNetworkComponent(NetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        self.t = CoordTransform(position, 1, 0)
        self.ids.append(
            self.canvas.create_polygon(*self.t.t(30, 20, 30, -20, -30, -20, -30, 20, -20, 20, -20, 30, 20, 30, 20, 20),
                                       fill="#f5f5f5",
                                       outline="#000000"))

        self.set_bindings()

        self.add_subcomponent(NodeHandle(canvas, self.t.t(-30, 0)))
        self.add_subcomponent(NodeHandle(canvas, self.t.t(30, 0)))
        self.add_subcomponent(NodeHandle(canvas, self.t.t(0, 30)))


class TeePipe(ThreeNodeNetworkComponent):

    def __init__(self, canvas, position, **kwargs):
        super().__init__(canvas, position, **kwargs)

        # add arrows
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, 20, 0), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, -15, +5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(-20, 0, -15, -5), fill="#333333"))

        self.ids.append(self.canvas.create_line(*self.t.t(0, 20, 0, 5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(0, 5, -5, 10), fill="#333333"))
        self.ids.append(self.canvas.create_line(*self.t.t(0, 5, 5, 10), fill="#333333"))


class Edge(SelectableComponent):

    def __init__(self, canvas, node_a, node_b):
        super().__init__(canvas)
        self.node_a = node_a
        self.node_b = node_b

        self.node_a.set_edge(self)
        self.node_b.set_edge(self)

        self.ids.append(canvas.create_line(*(self.node_a.get_pos() + self.node_b.get_pos())))

    def notify_movement(self):
        self.canvas.coords(self.ids[0], *(self.node_a.get_pos() + self.node_b.get_pos()))

    def delete(self):
        super().delete()
        self.node_a.set_edge(None)
        self.node_b.set_edge(None)


class ConnectTool(CanvasComponent):

    def __init__(self, canvas):
        super().__init__(canvas)
        self.node_a = None

        self.hidden = True

        self.line = canvas.create_line(0, 0, 0, 0)
        self._hide()

        self.ids.append(self.line)

        self.canvas.bind("<Motion>", self.set_coords)
        self.canvas.bind("<ButtonPress-3>", self.abort)

    def _hide(self):
        if not self.hidden:
            self.canvas.itemconfigure(self.line, state="hidden")
            self.hidden = True

    def _unhide(self):
        if self.hidden:
            self.canvas.itemconfigure(self.line, state="normal")
            self.hidden = False

    def set_coords(self, event):
        if self.node_a:
            self._unhide()
            mouse_pos = (
                self.canvas.canvasx(event.x),
                self.canvas.canvasy(event.y))

            self.canvas.coords(self.line, *(self.node_a.get_pos() + mouse_pos))

    def abort(self, event):
        self.node_a = None
        self._hide()

    def toggle(self, node):
        if not self.node_a:
            # start new edge
            self.node_a = node
            if self.node_a.edge:
                self.node_a.edge.delete()
            return
        else:
            # do not allow an edge to itself
            if node == self.node_a:
                return
            # end new edge
            self.node_b = node
            # delete existing edges
            if self.node_b.edge:
                self.node_b.edge.delete()
            # add new edge
            self.canvas.add_edge(Edge(self.canvas, self.node_a, self.node_b))
            self.node_a = None
            self.node_b = None
            self._hide()


class OriginMarker(CanvasComponent):

    def __init__(self, canvas):
        super().__init__(canvas)

        self.ids.append(self.canvas.create_line(-10, 0, 10, 0))
        self.ids.append(self.canvas.create_line(0, -10, 0, 10))
