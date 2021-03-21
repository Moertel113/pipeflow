import tkinter as tk
from tkinter import font as tkFont
import canvas
from gui import canvas
from gui.component_panel import ComponentPanel
from gui.control_panel import ControlPanel

SCALING = 4


class Application(tk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, kwargs)
        self.master = master
        self.scaling = SCALING

        self.dndmanager = DragAndDropManager(self)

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


if __name__ == "__main__":
    root = tk.Tk()
    root.tk.call('tk', 'scaling', SCALING)
    root.title("Pipe Flow Alpha")
    default_font = tkFont.nametofont("TkDefaultFont")
    default_font.configure(size=12)
    root.option_add("*Font", default_font)
    app = Application(master=root, width=800 * SCALING, height=600 * SCALING)
    app.mainloop()
