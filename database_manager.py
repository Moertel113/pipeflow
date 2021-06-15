import os
import yaml

valid_keys = ["name",
              "description",
              "zeta"]


class DataBase:

    def __init__(self, path):
        self.path = path

        self.data = self.__read_data()

    def __read_data(self):
        files = os.listdir(self.path)

        data = []

        for file_name in files:
            path_to_file = os.path.join(self.path, file_name)

            component = self.read_component(path_to_file)

            if component is not None:
                print(f"adding: {component}")
                data.append(component)

        return data

    def read_component(self, path_to_file):
        with open(path_to_file, "r") as file:
            component_dict = yaml.safe_load(file)

            print(f"reading {path_to_file} : {component_dict}")

            for key in component_dict:
                if key not in valid_keys:
                    print(f"{key} is not a valid key! valid keys: {valid_keys}")
                    return None

            for valid_key in valid_keys:
                if valid_key not in component_dict:
                    print(f"component config {path_to_file} is missing key {valid_key}")
                    return None

            return DataBaseComponent(component_dict["name"], component_dict["description"], component_dict["zeta"])


class DataBaseComponent:

    def __init__(self, name, description, zeta):
        self.name = name
        self.description = description

        if type(zeta) is not type(int()) or type(float()):
            # if zeta ist an int or float it is constant
            self.zeta_fnc = lambda re: zeta
        else:
            # create spline
            pass

    def get_name(self):
        return self.name

    def get_description(self):
        return self.description

    def get_zeta_fnc(self):
        return self.zeta_fnc

    def __str__(self):
        return f"{self.name}: '{self.description}'"

    def __repr__(self):
        return str(self)
