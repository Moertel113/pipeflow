import os
import yaml


class DataBase:

    def __init__(self, path):
        self.path = path

        self.data = self.__read_data()

    def __read_data(self):
        files = os.listdir(self.path)

        data = []

        for file_name in files:
            path_to_file = os.path.join(self.path, file_name)

            with open(path_to_file, "r") as file:
                component_dict = yaml.safe_load(file)

                print(f"reading {path_to_file} : {component_dict}")
                data.append(component_dict)
