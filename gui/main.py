import tkinter as tk
from tkinter import ttk
import canvas


class Application(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master = master

        self.control_panel = ControlPanel(self.master)
        self.control_panel.pack(side=tk.RIGHT)

        self.network_canvas = canvas.NetworkCanvas(self.master)
        self.network_canvas.pack(fill=tk.BOTH, expand=True)
        self.pack()


class ControlPanel(tk.Frame):
    def __init__(self, master):
        super().__init__(master)

        label = ttk.Label(self, text="Test")
        label.pack(fill=tk.X)
        label = ttk.Button(self, text="Add Component")
        label.pack(fill=tk.X)


if __name__ == "__main__":
    root = tk.Tk()
    root.tk.call('tk', 'scaling', 4.0)
    app = Application(master=root)
    app.mainloop()
