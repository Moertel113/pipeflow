import tkinter as tk
import tkinter.messagebox
from tkinter import ttk
import gui.network_components
from tkinter import messagebox
from model import flow_graph


class ControlPanel(tk.Frame):

    def __init__(self, master):
        super().__init__(master)
        self.scaling = master.scaling
        self.padding = 3 * self.scaling

        label = ttk.Label(self, text="Information")

        self.property_editor = PropertyEditor(self, "Properties")
        self.result_viewer = ResultsViewer(self, "Results")

        self.btn_calculate = ttk.Button(self, text="Calculate Network")

        self.rowconfigure(3, weight=1)

        label.grid(column=0, row=0, padx=self.padding, pady=self.padding, sticky=tk.EW)
        self.property_editor.grid(column=0, row=1, padx=self.padding, pady=self.padding)
        self.result_viewer.grid(column=0, row=2, padx=self.padding, pady=self.padding)
        self.btn_calculate.grid(column=0, row=3, padx=self.padding, pady=self.padding, sticky=tk.EW + tk.S)
        self.btn_calculate.bind("<Button-1>", lambda e: master.calculate())

    def set_selection(self, selection):
        if selection and isinstance(selection, gui.network_components.NetworkComponent):
            self.property_editor.set_seletcion(selection)
            self.result_viewer.set_selection(selection)

        self.property_editor.grid(column=0, row=1, padx=self.padding, pady=self.padding, sticky=tk.EW)
        self.result_viewer.grid(column=0, row=2, padx=self.padding, pady=self.padding, sticky=tk.EW)

    def update_information(self):
        self.property_editor.update_information()
        self.result_viewer.update_information()

        self.property_editor.grid(column=0, row=1, padx=self.padding, pady=self.padding, sticky=tk.EW)
        self.result_viewer.grid(column=0, row=2, padx=self.padding, pady=self.padding, sticky=tk.EW)


class PropertyEditor(tk.Frame):

    def __init__(self, master, heading):
        super(PropertyEditor, self).__init__(master)
        self.scaling = master.scaling
        self.padding = self.scaling * 1
        self.heading = heading
        self.selection = None

    def _heading(self):
        ttk.Label(self, text=self.heading).grid(column=0, columnspan=2, row=0, sticky=tk.NSEW,
                                                pady=2 * self.padding)

    def set_seletcion(self, selection):
        self.selection = selection
        self.update_information()

    def update_information(self):
        properties = self.selection.get_properties()

        # clear frame
        for widget in self.winfo_children():
            widget.destroy()
        # add new info
        self._heading()
        line = 2
        ttk.Label(self, text="Type").grid(column=0,
                                          row=1, padx=self.padding, pady=self.padding, sticky=tk.NSEW)
        ttk.Label(self, text=self.selection.get_type()).grid(column=1, row=1, padx=self.padding,
                                                             pady=self.padding, sticky=tk.NSEW)

        def on_return(event, property):

            def reset_field():
                event.widget.delete(0, "end")
                event.widget.insert(0, str(properties[property]))

            raw_value = event.widget.get()

            if property == "name":
                self.selection.set_property(property, str(raw_value))
            elif property == "reynold_spline_values" or property == "zeta_spline_values":
                try:
                    value = [float(i) for i in raw_value[1:-1].split(",")]
                    self.selection.set_property(property, value)
                except ValueError as e:
                    tkinter.messagebox.showinfo("Input Error", f"While trying to read the list an error occured: {e}")
                    reset_field()
                    return
            else:
                try:
                    value = float(raw_value)

                    if isinstance(properties[property], flow_graph.Variable):
                        properties[property].set_value(value)
                    else:
                        self.selection.set_property(property, value)
                except ValueError as e:
                    tkinter.messagebox.showinfo("Input Error", f"While trying to read the float an error occured: {e}")
                    reset_field()

            self.update_information()

        for property in properties:
            ttk.Label(self, text=property).grid(column=0,
                                                row=line, padx=self.padding, pady=self.padding, sticky=tk.NSEW)
            e = ttk.Entry(self)
            e.grid(column=1, row=line, padx=self.padding, pady=self.padding, sticky=tk.NSEW)
            if isinstance(properties[property], flow_graph.Variable):
                e.insert(0, str(properties[property].get_value()))
            else:
                e.insert(0, str(properties[property]))
            e.bind("<Return>", lambda event, p=property: on_return(event, p))
            e.bind("<FocusOut>", lambda event, p=property: on_return(event, p))
            line += 1


class ResultsViewer(tk.Frame):

    def __init__(self, master, heading):
        super().__init__(master)
        self.scaling = master.scaling
        self.padding = self.scaling * 1
        self.heading = heading
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.selection = None

        self._heading()

    def _heading(self):
        ttk.Label(self, text=self.heading).grid(column=0, columnspan=2, row=0, sticky=tk.NSEW, pady=2 * self.padding)

    def set_selection(self, selection):
        self.selection = selection
        self.update_information()

    def update_information(self):
        properties = self.selection.get_results()
        # clear frame
        for widget in self.winfo_children():
            widget.destroy()
        # add new info
        self._heading()
        line = 1
        for property in properties:
            ttk.Label(self, text=property).grid(column=0,
                                                row=line, padx=self.padding, pady=self.padding, sticky=tk.NSEW)
            text = properties[property]
            # text = properties[property]
            ttk.Label(self, text=text).grid(column=1, row=line, padx=self.padding,
                                            pady=self.padding, sticky=tk.NSEW)
            line += 1
