from gui.helper import CoordTransform


class CanvasComponent:

    def __init__(self, canvas):
        self.canvas = canvas
        self.ids = []

    def intersects(self, x, y, size):
        return bool(set(self.ids).intersection(self.canvas.find_overlapping(x - size, y - size, x + size, y + size)))

    def get_ids(self):
        return self.ids

    def delete(self):
        for id in self.ids:
            self.canvas.delete(id)


class Edge(CanvasComponent):

    def __init__(self, canvas, node_a, node_b):
        super().__init__(canvas)
        self.node_a = node_a
        self.node_b = node_b

        self.node_a.set_edge(self)
        self.node_b.set_edge(self)

        self.ids.append(canvas.create_line(*(self.node_a.get_pos() + self.node_b.get_pos())))

    def notify_movement(self):
        self.canvas.coords(self.ids[0], *(self.node_a.get_pos() + self.node_b.get_pos()))

    def destroy(self):
        self.node_a.set_edge(None)
        self.node_b.set_edge(None)

        super().delete()

        self.canvas.edges.remove(self)


class FloatingComponent(CanvasComponent):

    def __init__(self, canvas):
        super().__init__(canvas)
        self.sub_components = []

    def scale(self, factor, position=(0, 0)):
        for id in self.ids:
            self.canvas.scale(id, position[0], position[1], factor, factor)

    def get_pos(self):
        bbox = self.canvas.bbox(*tuple(self.ids))
        return (bbox[2] - bbox[0]) / 2 + bbox[0], (bbox[3] - bbox[1]) / 2 + bbox[1]

    def set_pos(self, x, y):
        for id in self.ids:
            self.canvas.move(id, x, y)

    def move_to(self, x, y):
        self.set_pos(x - self.canvas.dragging_component_mark[0], y - self.canvas.dragging_component_mark[1])

    def add_subcomponent(self, component):
        self.ids += component.ids
        self.sub_components.append(component)


class OriginMarker(CanvasComponent):

    def __init__(self, canvas):
        super().__init__(canvas)

        self.ids.append(self.canvas.create_line(-10, 0, 10, 0))
        self.ids.append(self.canvas.create_line(0, -10, 0, 10))


class Pipe(FloatingComponent):

    def __init__(self, canvas, pos, scale=1):
        super().__init__(canvas)

        t = CoordTransform(pos, scale, 0)
        self.ids.append(
            self.canvas.create_polygon(*t.t(30, 20, 30, -20, -30, -20, -30, 20), fill="#fefefe", outline="#000000"))
        self.ids.append(self.canvas.create_line(*t.t(-20, 0, 20, 0), fill="#333333"))
        self.ids.append(self.canvas.create_line(*t.t(-20, 0, -15, +5), fill="#333333"))
        self.ids.append(self.canvas.create_line(*t.t(-20, 0, -15, -5), fill="#333333"))

        self.add_subcomponent(NodeHandle(canvas, t.t(-30, 0)))
        self.add_subcomponent(NodeHandle(canvas, t.t(30, 0)))

        print(self.get_pos())

    def move_to(self, x, y):
        for sc in self.sub_components:
            sc.notify_movement()
        super().move_to(x, y)


class NodeHandle(FloatingComponent):

    def __init__(self, canvas, pos):
        super().__init__(canvas)
        self.edge = None

        def circle(x, y, r, **kwargs):
            return self.canvas.create_oval(x - r, y - r, x + r, y + r, **kwargs)

        c = circle(pos[0], pos[1], 3, fill="#992222", activefill="#ef0000")
        self.canvas.tag_bind(c, "<Button-1>", self.on_click)
        self.ids.append(c)

    def on_click(self, event):
        print("click")
        self.canvas.connect_tool.toggle(self)

    def set_edge(self, edge):
        self.edge = edge

    def notify_movement(self):
        if self.edge:
            self.edge.notify_movement()


class ConnectTool(CanvasComponent):

    def __init__(self, canvas):
        super().__init__(canvas)
        self.node_a = None

        self.hidden = True

        self.line = canvas.create_line(0, 0, 0, 0)
        self._hide()

        self.ids.append(self.line)

        self.canvas.bind("<Motion>", self.set_coords)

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

    def toggle(self, node):
        if not self.node_a:
            # start new edge
            self.node_a = node
            return
        else:
            # do not allow an edge to itself
            if node == self.node_a:
                return
            # end new edge
            self.node_b = node
            # delete existing edges
            if self.node_b.edge:
                self.node_b.edge.destroy()
            if self.node_a.edge:
                self.node_a.edge.destroy()
            # add new edge
            self.canvas.add_edge(Edge(self.canvas, self.node_a, self.node_b))
            self.node_a = None
            self.node_b = None
            self._hide()
