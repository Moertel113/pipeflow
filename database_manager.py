import os
import yaml
from scipy.interpolate import Akima1DInterpolator
import numpy as np
from dataclasses import dataclass

valid_keys = ["name",
              "description",
              "zeta"]


class DataBase:

    def __init__(self):
        self.data = []

    def add_components_from_directory(self, path):
        files = os.listdir(path)

        for file_name in files:
            path_to_file = os.path.join(path, file_name)
            self.add_component_from_file(path_to_file)

    def add_component_from_file(self, path_to_file):
        with open(path_to_file, "r") as file:
            component_dict = yaml.safe_load(file)

            print(f"reading {path_to_file} : {component_dict}")

            for key in component_dict:
                if key not in valid_keys:
                    print(f"{key} is not a valid key! valid keys: {valid_keys}")
                    return

            for valid_key in valid_keys:
                if valid_key not in component_dict:
                    print(f"component config {path_to_file} is missing key {valid_key}")
                    return

            try:
                zeta = float(component_dict["zeta"])
                zeta_fnc = lambda re: zeta
            except TypeError:
                # create spline
                reynolds = []
                zeta = []
                print(component_dict["zeta"])
                for re in component_dict["zeta"]:
                    reynolds.append(re)
                    zeta.append(component_dict["zeta"][re])

                zeta_fnc = lambda re: float(Akima1DInterpolator(np.array(reynolds), np.array(zeta))(re))

            self.data.append(
                DataBaseComponent(component_dict["name"], component_dict["description"], zeta_fnc))


@dataclass(frozen=True, order=True)
class DataBaseComponent:
    name: str
    description: str
    zeta_function: callable
