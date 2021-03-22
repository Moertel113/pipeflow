import tkinter as tk
from tkinter import font as tkFont
import pipeflow.gui.canvas as canvas
from pipeflow.gui.component_panel import ComponentPanel
from pipeflow.gui.control_panel import ControlPanel


class Application(tk.Frame):
    def __init__(self, scaling, **kwargs):
        self.root = tk.Tk()
        super().__init__(self.root, kwargs)
        self.scaling = scaling
        self.root.tk.call('tk', 'scaling', self.scaling)
        self.root.title("Pipe Flow Alpha")
        default_font = tkFont.nametofont("TkDefaultFont")
        default_font.configure(size=12)
        self.root.option_add("*Font", default_font)

        self.dndmanager = DragAndDropManager(self, self.root)

        self.network_canvas = canvas.NetworkCanvas(self, height=5000, width=5000, bg="#fefefe")

        self.component_panel = ComponentPanel(self, self.dndmanager)
        self.component_panel.pack(side=tk.LEFT, fill=tk.Y, expand=False)

        self.control_panel = ControlPanel(self)
        self.control_panel.pack(side=tk.RIGHT, fill=tk.Y, expand=False)

        self.network_canvas.pack(expand=True)

        self.pack()

        self.network_canvas.reset_view()

    def notify_selection(self, selection):
        self.control_panel.set_selection(selection)

    def calculate(self):
        self.network_canvas.calculate()


class DragAndDropManager:

    def __init__(self, master, root):
        self.master = master
        self.root = root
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
        self.draged_widget.place(x=self.master.winfo_pointerx() - self.master.winfo_rootx() + 2,
                                 y=self.master.winfo_pointery() - self.master.winfo_rooty() + 2)

    def on_drag(self, event):
        if self.draged_widget:
            self.draged_widget.place(x=self.master.winfo_pointerx() - self.master.winfo_rootx() + 2,
                                     y=self.master.winfo_pointery() - self.master.winfo_rooty() + 2)

    def on_drop(self, event):
        if self.draged_widget:
            target_widget = self.root.winfo_containing(*self.root.winfo_pointerxy())
            x, y = target_widget.winfo_pointerxy()
            if isinstance(target_widget, canvas.NetworkCanvas):
                target_widget.add_component(event.widget.component_class, x - target_widget.winfo_rootx(),
                                            y - target_widget.winfo_rooty())
                # self.root.winfo_pointerx() - self.root.winfo_rootx() + event.widget.winfo_rootx(),
                # self.root.winfo_pointery() - self.root.winfo_rooty())
        self.draged_widget.destroy()
        self.draged_widget = None
