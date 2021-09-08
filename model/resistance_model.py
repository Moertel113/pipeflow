from scipy import optimize
from scipy.interpolate import Akima1DInterpolator
import numpy as np
import math


class ResistanceModelInterface:

    def __init__(self, properties):
        self.properties = properties

    def calculate_r(self, pressure_difference, volume_flow):
        pass


class ZetaModel(ResistanceModelInterface):

    def __init__(self, properties, fluid_density):
        super(ZetaModel, self).__init__(properties)
        self.properties = properties
        self.fluid_density = fluid_density

    def calculate_r(self, pressure_difference, volume_flow):
        """
        calculates hydraulic resistance based on zeta
        :param pressure_difference: the pressure difference ist not used in this model
        :param volume_flow: the current volume flow at this edge
        :return: hydraulic resistance
        """
        return (8 * self.fluid_density * self.properties["zeta"]) / (math.pi ** 2 * self.properties["diameter"] ** 4)


class InvalidSplineDimensionsError(Exception):
    "exception when the dimension for the spline interpolation are incorrect"
    pass


class SplineZetaModel(ResistanceModelInterface):

    def __init__(self, properties, fluid_density, fluid_dyn_viscosity):
        super(SplineZetaModel, self).__init__({})
        self.fluid_density = fluid_density
        self.fluid_dyn_viscosity = fluid_dyn_viscosity
        self.properties = properties

        if len(self.properties["reynold_spline_values"]) < 2:
            raise InvalidSplineDimensionsError("reynolds_values_array must have at least 2 elements")
        if len(self.properties["zeta_spline_values"]) < 2:
            raise InvalidSplineDimensionsError("zeta_values_array must have at least 2 elements")
        if len(self.properties["reynold_spline_values"]) != len(self.properties["zeta_spline_values"]):
            raise InvalidSplineDimensionsError(
                "zeta_values_array and reynolds_values_array should have the same dimension")

        self.spline = self.interextra(self.properties["reynold_spline_values"], self.properties["zeta_spline_values"])

    def interextra(self, x, y):
        inter = Akima1DInterpolator(x, y)
        extra = lambda thex: np.interp([thex], x, y)

        def mapping(newx):
            if newx < min(x) or newx > max(x):
                return float(extra(newx))
            else:
                return float(inter(newx))

        return mapping

    def calculate_r(self, pressure_difference, volume_flow):
        """
        calculates hydraulic resistance based on zeta
        :param pressure_difference: the pressure difference ist not used in this model
        :param volume_flow: the current volume flow at this edge
        :return: hydraulic resistance
        """
        v = (4 * abs(volume_flow)) / (math.pi * self.properties["diameter"] ** 2)
        reynold = v * self.properties["diameter"] / self.fluid_dyn_viscosity
        return (8 * self.fluid_density * self.spline(reynold)) / (math.pi ** 2)


class DarcyWeissbachModel(ResistanceModelInterface):
    # transition region of laminar to turbulent flow
    RE_KRIT = 3000

    def __init__(self, properties, fluid_density, fluid_dyn_viscosity):
        super(DarcyWeissbachModel, self).__init__(properties)
        self.fluid_density = fluid_density
        self.fluid_dyn_viscosity = fluid_dyn_viscosity

    def _calculate_lambda(self, volume_flow):
        """
        calculates the friction factor lambda
        :param volume_flow: volume_flow
        :return: lambda
        """
        v = (4 * abs(volume_flow)) / (math.pi * self.properties["diameter"] ** 2)
        reynold = v * self.properties["diameter"] / self.fluid_dyn_viscosity
        relative_roughness = self.properties["diameter"] / self.properties["roughness"]

        def laminar_lambda(reynolds):
            """
            lambda function for laminar flow
            :param reynolds: reynolds number
            :return: lambda
            """
            return 64 / reynolds

        def turbulent_lambda(reynolds, relative_roughness):
            """
            lambda function for turbulent flow
            :param reynolds: reynolds number
            :param relative_roughness: diameter / roughness
            :return: lamba
            """

            def colebrook_white(l):
                """
                implicit colebrook white equation for turbulent flow
                :param l: lambda
                :return:
                """
                return abs(
                    1 / math.sqrt(l) + 2 * math.log10(2.51 / (reynolds * math.sqrt(l)) + 1 / 3.71 / relative_roughness))

            # solve implicit colebrook white with scipy
            return optimize.minimize_scalar(colebrook_white, method="bounded", bounds=(0.01, 0.1)).x

        # decide if the flow is turbulent or laminar
        if reynold < self.RE_KRIT:
            return laminar_lambda(reynold)
        else:
            return turbulent_lambda(reynold, relative_roughness)

    def calculate_r(self, pressure_difference, volume_flow):
        """
        calculates the hydraulic resistance of an edge
        :param pressure_difference: the pressure difference ist not used in this model
        :param volume_flow: the current volume flow at this edge
        :return: hydraulic resistance
        """

        hyd_r = (8 * self.fluid_density * self._calculate_lambda(volume_flow) * self.properties["length"]) / \
                (math.pi ** 2 * self.properties["diameter"] ** 5)
        return hyd_r


class FlowControlModel(ResistanceModelInterface):
    def __init__(self, properties):
        super(FlowControlModel, self).__init__(properties)

    def calculate_r(self, pressure_difference, volume_flow):
        """
        calculate R so that the desired volume flow is achieved at the given pressure difference
        :param pressure_difference: the current pressure difference at the edge
        :param volume_flow: the current volume flow is not use in this model
        :return:
        """
        print(volume_flow)
        r = pressure_difference / (self.properties["volume_flow"] ** 2)
        # the resistance must be positive, the flow control can not increase pressure like a pump
        print(r)
        if r >= 0:
            return r
        else:
            return 0


class TempTJunctionModel(ResistanceModelInterface):
    def __init__(self, properties, key, fluid_density):
        super(TempTJunctionModel, self).__init__(properties)
        self.fluid_density = fluid_density
        self.key = key

    def calculate_r(self, pressure_difference, volume_flow):
        """
        calculates hydraulic resistance based on zeta
        :param pressure_difference: the pressure difference ist not used in this model
        :param volume_flow: the current volume flow at this edge
        :return: hydraulic resistance
        """
        return (8 * self.fluid_density * self.properties[f"zeta_{self.key}"]) / (
                math.pi ** 2 * self.properties[f"diameter_{self.key}"] ** 4)


class NoResistance(ResistanceModelInterface):

    def calculate_r(self, pressure_difference, volume_flow):
        """
        always returns no resistance
        :param pressure_difference: pressure difference ist not used
        :param volume_flow: volume flow is not used
        :return:
        """
        return 0
