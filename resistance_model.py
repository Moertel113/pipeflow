from scipy import optimize
import math


class ResistanceModelInterface:

    def calculate_r(self, volume_flow):
        pass


class HagenPoiseuilleModel(ResistanceModelInterface):

    def __init__(self, length, diameter, roughness, pressure_loss_zeta, fluid_density, fluid_dyn_viscosity):
        self.length = length
        self.diameter = diameter
        self.roughness = roughness
        self.pressure_loss_zeta = pressure_loss_zeta
        self.fluid_density = fluid_density
        self.fluid_dyn_viscosity = fluid_dyn_viscosity

    def _colbrook_white(self, lamb, reynold, roughness, diameter):
        """
        recursive coolbrook white formula to calculate lambda
        :param lamb: friction factor
        :param reynold: reynolds number of the fluid
        :param roughness: roughness of the pipe
        :param diameter: diameter of the pipe
        :return:
        """
        return pow(lamb, -.5) + 2 * math.log10(1.51 / reynold / pow(lamb, .5) + roughness / 3.71 / diameter)

    def calculate_r(self, volume_flow):
        """
        calculates the hydraulic resistance of an edge
        :param volume_flow: volume_flow of edge
        :return: hydraulic resistance
        """
        velocity = volume_flow / (4 * math.pi * (.5 * self.diameter) ** 2)

        reynold = abs((self.diameter * velocity) / self.fluid_dyn_viscosity)

        # solve for lambda by optimizing coolbrook white
        lamb = optimize.newton(self._colbrook_white, 0.001,
                               args=(reynold, self.roughness, self.diameter * 1000))

        hyd_r = (8 * self.fluid_density) / (math.pi ** 2 * self.diameter ** 4) * (
                self.pressure_loss_zeta + (lamb * self.length) / self.diameter)
        return hyd_r


class TempTJunctionModel(ResistanceModelInterface):
    def __init__(self, diameter, zeta, central_node, fluid_density, fluid_dyn_viscosity):
        self.diameter = diameter
        self.zeta = zeta
        self.central_node = central_node
        self.fluid_density = fluid_density
        self.fluid_dyn_viscosity = fluid_dyn_viscosity

    def calculate_r(self, volume_flow):
        return (8 * self.fluid_density * self.zeta) / (math.pi ** 2 * self.diameter * 1000 ** 4)
