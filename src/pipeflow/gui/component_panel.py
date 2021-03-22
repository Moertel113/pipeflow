import tkinter as tk
from tkinter import ttk

from src.pipeflow.model import component
import src.pipeflow.gui.network_components


class ComponentPanel(tk.Frame):
    def __init__(self, master, dndmanager):
        super().__init__(master)
        self.scaling = master.scaling

        label = ttk.Label(self, text="Components")
        label.pack(fill=tk.X, padx=3 * self.scaling, pady=3 * self.scaling, side=tk.TOP)

        component_selector = tk.Frame(self)

        zeta_pipe_icon = ComponentIcon(self, src.pipe_flow.gui.network_components.ZetaPipe)
        hg_pipe_icon = ComponentIcon(self, src.pipe_flow.gui.network_components.HagenPoiseuillePipe)
        control_icon = ComponentIcon(self, src.pipe_flow.gui.network_components.FlowController)
        tee_pipe_icon = ComponentIcon(self, src.pipe_flow.gui.network_components.TeePipe)
        pump_icon = ComponentIcon(self, src.pipe_flow.gui.network_components.Pump)

        dndmanager.add_dragable(zeta_pipe_icon)
        dndmanager.add_dragable(hg_pipe_icon)
        dndmanager.add_dragable(control_icon)
        dndmanager.add_dragable(tee_pipe_icon)
        dndmanager.add_dragable(pump_icon)

        zeta_pipe_icon.pack(side=tk.TOP)
        hg_pipe_icon.pack(side=tk.TOP)
        control_icon.pack(side=tk.TOP)
        tee_pipe_icon.pack(side=tk.TOP)
        pump_icon.pack(side=tk.TOP)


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
        self.pack()
