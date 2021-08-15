import yaml
import model.component
import gui.network_components
import tkinter.messagebox

component_types = {"ZetaPipe": model.component.ZetaPipe,
                   "SplineZetaPipe": model.component.SplineZetaPipe,
                   "HagenPoiseuillePipe": model.component.HagenPoiseuillePipe,
                   "FlowController": model.component.FlowController,
                   "Pump": model.component.Pump,
                   "TJunction": model.component.TJunction
                   }

component_mapping = {model.component.ZetaPipe: gui.network_components.ZetaPipe,
                     model.component.SplineZetaPipe: None,
                     model.component.HagenPoiseuillePipe: gui.network_components.HagenPoiseuillePipe,
                     model.component.FlowController: gui.network_components.FlowController,
                     model.component.Pump: gui.network_components.Pump,
                     model.component.TJunction: gui.network_components.TeePipe}

keys = {"type", "properties"}


class ComponentKeyError(KeyError):
    pass


def read_component(path_to_file):
    with open(path_to_file, "r") as file:
        component_dict = yaml.safe_load(file)

        print(f"reading {path_to_file} : {component_dict}")

        if not component_dict.keys() == keys:
            required = keys.difference(component_dict.keys())
            unknown = {*component_dict}.difference(keys)
            raise ComponentKeyError(f"missing keys {required if required else '{}'}, "
                                    f"unknown keys {unknown if unknown else '{}'}")

        component_type = component_types[component_dict["type"]]
        component_properties = component_dict["properties"]

        print(f"type: {component_type}")

        valid_property_keys = component_type.PROPERTIES

        if not component_properties.keys() == valid_property_keys:
            required = valid_property_keys.difference(component_properties.keys())
            unknown = {*component_properties}.difference(valid_property_keys)
            raise ComponentKeyError(f"missing keys {required if required else '{}'}, "
                                    f"unknown keys {unknown if unknown else '{}'}")

        return component_type, component_properties


def add_component_from_file(canvas, path_to_file):
    try:
        component_type, component_properties = read_component(path_to_file)

        new_component = component_mapping[component_type](canvas, (0, 0))
        for p in component_properties:
            new_component.set_property(p, component_properties[p])

        canvas.add_component_instance(new_component, 0, 0)

    except ComponentKeyError as error:
        tkinter.messagebox.showinfo("Error while reading file",
                                    f"An error appeared while reading the component file '{path_to_file}'. The keys are invalid: \n {error}")
    except Exception:
        tkinter.messagebox.showinfo("Error while reading file",
                                    f"The structure of file '{path_to_file}' seems invalid. See documentation to fix the issue")
