import tkinter as tk
from tkinter import ttk

from model import component
import gui.network_components


class ComponentPanel(tk.Frame):
    def __init__(self, master, dndmanager, vertical=True):
        super().__init__(master)
        self.scaling = master.scaling
        self.config(bg="#EEEEEE")

        label = ttk.Label(self, text="Components")
        label.grid(row=0, column=0, padx=3 * self.scaling, pady=6 * self.scaling, sticky=tk.EW)

        components = [ComponentIcon(self, gui.network_components.ZetaPipe),
                      ComponentIcon(self, gui.network_components.SplineZetaPipe),
                      ComponentIcon(self, gui.network_components.DarcyWeissbachPipe),
                      ComponentIcon(self, gui.network_components.FlowController),
                      ComponentIcon(self, gui.network_components.TeePipe),
                      ComponentIcon(self, gui.network_components.PressureSource)
                      ]

        row = 1
        column = 0

        for component in components:
            dndmanager.add_dragable(component)
            component.grid(row=row, column=column)
            ttk.Label(self, text=component.component_class.__name__).grid(row=row + 1, column=column,
                                                                          padx=6 * self.scaling,
                                                                          pady=6 * self.scaling, sticky=tk.EW)
            if vertical:
                row += 2
            else:
                column += 1


class ComponentIcon(tk.Canvas):
    SIZE = 80

    def __init__(self, master, component_class):
        super().__init__(master)
        self.scaling = master.scaling
        self.component_class = component_class
        self.component_graph = component.ComponentGraph(1.2041, 1.825e-5)

        self.configure(width=self.SIZE * self.scaling, height=self.SIZE * self.scaling, cursor="hand1")
        c = self.component_class(self, (0, 0), disable=True)
        # center canvas
        scale_factor = self.canvasx(self.SIZE * self.scaling) / max(c.get_dimensions())
        self.scan_mark(0, 0)
        self.scan_dragto(int(self.canvasx(self.SIZE * self.scaling / 2)),
                         int(self.canvasx(self.SIZE * self.scaling / 2)), gain=1)
        c.scale(scale_factor)
