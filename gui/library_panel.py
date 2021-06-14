import tkinter as tk
from tkinter import ttk


class LibraryPanel(tk.Frame):
    def __init__(self,master):
        super().__init__(master)

        label = ttk.Label(self, text="Component Library")
        label.grid(row=0, column=0, padx=3 * master.scaling, pady=3 * master.scaling, sticky=tk.EW)