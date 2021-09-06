import tkinter as tk
from tkinter import font as tkFont
from tkinter import filedialog
from gui import canvas
from gui.component_panel import ComponentPanel
from gui.control_panel import ControlPanel
import gui.component_parser

from pathlib import Path
import os

VERSION = 1.0


class Application(tk.Frame):
    def __init__(self, scaling, **kwargs):
        self.root = tk.Tk()
        super().__init__(self.root, kwargs)
        self.scaling = scaling
        self.root.tk.call('tk', 'scaling', self.scaling)
        self.root.title(f"Pipeflow {VERSION}")
        default_font = tkFont.nametofont("TkDefaultFont")
        default_font.configure(size=12)
        self.root.option_add("*Font", default_font)

        self.dndmanager = DragAndDropManager(self, self.root)

        self.network_canvas = canvas.NetworkCanvas(self, height=5000, width=5000, bg="#fefefe")

        self.component_panel = ComponentPanel(self, self.dndmanager, vertical=False)
        self.component_panel.pack(side=tk.TOP, fill=tk.X, expand=False)

        self.control_panel = ControlPanel(self)
        self.control_panel.pack(side=tk.RIGHT, fill=tk.Y, expand=False)

        self.network_canvas.pack(expand=True)

        self.menu_bar = MenuBar(self.winfo_toplevel(), self.network_canvas)

        self.pack()

        self.network_canvas.reset_view()

    def notify_selection(self, selection):
        self.control_panel.set_selection(selection)

    def calculate(self):
        self.network_canvas.calculate()
        self.control_panel.update_information()


class MenuBar:
    def __init__(self, master, network_canvas):
        self.top = master
        self.network_canvas = network_canvas
        self.menu_bar = tk.Menu(self.top)

        self.default_component_dir = str(Path.home())

        file_menu = SubMenu(self.menu_bar, "File",
                            {"Add Component from File": self.__add_component, "Quit": self.top.quit})
        edit_menu = SubMenu(self.menu_bar, "Edit",
                            {"Delete": self.network_canvas.on_delete, "Select All": self.network_canvas.on_select_all})
        view_menu = SubMenu(self.menu_bar, "View",
                            {"Reset": self.network_canvas.reset_view, "Zoom In": self.network_canvas.zoom_in,
                             "Zoom Out": self.network_canvas.zoom_out})
        # help_menu = SubMenu(self.menu_bar, "Help", {"About": None})

        self.top["menu"] = self.menu_bar

    def __about(self):
        print("About")

    def __add_component(self):
        # open file dialog
        path_to_file = filedialog.askopenfilename(title="Choose a component", initialdir=self.default_component_dir)
        # save default path
        self.default_component_dir = str(os.path.dirname(path_to_file))
        # add component from file
        if not path_to_file:
            # no nothing if no file is selected
            return

        print(f"adding component from file: {path_to_file}")

        gui.component_parser.add_component_from_file(self.network_canvas, path_to_file)


class SubMenu(tk.Menu):
    def __init__(self, menu, label, commands):
        super(SubMenu, self).__init__(menu)
        self.menu = menu
        for name in commands:
            self.add_command(label=name, command=commands[name])
        self.menu.add_cascade(label=label, menu=self)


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
