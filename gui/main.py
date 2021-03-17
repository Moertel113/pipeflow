import tkinter as tk
from tkinter import ttk
from tkinter import font as tkFont
import canvas
import gui.canvas_components

SCALING = 4


class Application(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master = master

        self.dndmanager = DragAndDropManager(self)

        self.control_panel = ControlPanel(self, self.dndmanager)
        self.control_panel.pack(side=tk.RIGHT)

        self.network_canvas = canvas.NetworkCanvas(self)
        self.network_canvas.pack(fill=tk.BOTH, expand=True)

        self.pack()

        self.network_canvas.reset_view()


class DragAndDropManager:

    def __init__(self, master):
        self.master = master
        self.draged_widget = None
        self.x_mark = 0
        self.y_mark = 0

    def add_dragable(self, widget):
        widget.bind("<ButtonPress-1>", self.on_start)
        widget.bind("<B1-Motion>", self.on_drag)
        widget.configure(cursor="hand1")
        widget.bind("<ButtonRelease-1>", self.on_drop)

    def on_start(self, event):
        # create clone of widget that is dragged
        self.draged_widget = event.widget.__class__(self.master, event.widget.component_class)
        self.draged_widget.place(x=root.winfo_pointerx() - root.winfo_rootx() + 2,
                                 y=root.winfo_pointery() - root.winfo_rooty() + 2)

    def on_drag(self, event):
        if self.draged_widget:
            self.draged_widget.place(x=root.winfo_pointerx() - root.winfo_rootx() + 2,
                                     y=root.winfo_pointery() - root.winfo_rooty() + 2)

    def on_drop(self, event):
        if self.draged_widget:
            x, y = root.winfo_pointerxy()
            target_widget = root.winfo_containing(x, y)
            if isinstance(target_widget, canvas.NetworkCanvas):
                target_widget.add_component(event.widget.component_class,
                                            root.winfo_pointerx() - root.winfo_rootx(),
                                            root.winfo_pointery() - root.winfo_rooty())
                self.draged_widget.destroy()
                self.draged_widget = None


class ControlPanel(tk.Frame):
    def __init__(self, master, dndmanager):
        super().__init__(master)

        label = ttk.Label(self, text="Control Panel")
        label.pack(fill=tk.X, padx=3 * SCALING, side=tk.TOP, anchor=tk.NW)

        component_selector = tk.Frame(self)

        pipe_icon = ComponentIcon(self, gui.canvas_components.Pipe)
        tee_pipe_icon = ComponentIcon(self, gui.canvas_components.TeePipe)
        dndmanager.add_dragable(pipe_icon)
        dndmanager.add_dragable(tee_pipe_icon)


class ComponentIcon(tk.Canvas):
    SIZE = 30

    def __init__(self, master, component_class):
        super().__init__(master)
        self.component_class = component_class

        self.configure(width=self.SIZE * SCALING, height=self.SIZE * SCALING, cursor="hand1")
        c = self.component_class(self, (0, 0))
        # center canvas
        scale_factor = self.canvasx(self.SIZE * SCALING) / max(c.get_dimensions())
        self.scan_mark(0, 0)
        self.scan_dragto(int(self.canvasx(self.SIZE * SCALING / 2)), int(self.canvasx(self.SIZE * SCALING / 2)), gain=1)
        c.scale(scale_factor)
        self.pack()


if __name__ == "__main__":
    root = tk.Tk()
    root.tk.call('tk', 'scaling', SCALING)
    root.title("Pipe Flow Alpha")
    default_font = tkFont.nametofont("TkDefaultFont")
    default_font.configure(size=12)
    root.option_add("*Font", default_font)
    app = Application(master=root)
    app.mainloop()
