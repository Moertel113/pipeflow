from scipy import optimize
import math


class ResistanceModelInterface:

    def calculate_r(self, pressure_difference, volume_flow):
        pass


class ZetaModel(ResistanceModelInterface):

    def __init__(self, zeta, fluid_density):
        self.zeta = zeta
        self.fluid_density = fluid_density

    def calculate_r(self, pressure_difference, volume_flow):
        """
        calculates hydraulic resistance based on zeta
        :param pressure_difference:
        :param volume_flow:
        :return: hydraulic resistance
        """
        return (8 * self.fluid_density * self.zeta) / (math.pi ** 2)


class HagenPoiseuilleModel(ResistanceModelInterface):
    # transition region of laminar to turbulent flow
    RE_KRIT = 3000

    def __init__(self, length, diameter, roughness, zeta, fluid_density, fluid_dyn_viscosity):
        self.length = length
        self.diameter = diameter
        self.roughness = roughness
        self.pressure_loss_zeta = zeta
        self.fluid_density = fluid_density
        self.fluid_dyn_viscosity = fluid_dyn_viscosity

    def _calculate_lambda(self, volume_flow):
        """
        calculates the friction factor lambda
        :param volume_flow: volume_flow
        :return: lambda
        """
        v = (4 * volume_flow) / (math.pi * self.diameter ** 2)
        reynold = v * self.diameter / self.fluid_dyn_viscosity
        relative_roughness = self.diameter / self.roughness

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
        :param pressure_difference:  pressure difference at edge
        :param volume_flow: volume_flow of edge
        :return: hydraulic resistance
        """
        hyd_r = (8 * self.fluid_density) / (math.pi ** 2) * (
                self.pressure_loss_zeta + self._calculate_lambda(volume_flow) * (self.length / self.diameter ** 5))
        return hyd_r


class FlowControlModel(ResistanceModelInterface):
    def __init__(self, desired_volume_flow):
        self.desired_volume_flow = desired_volume_flow

    def calculate_r(self, pressure_difference, volume_flow):
        """
        calculate R so that the desired volume flow is achieved at the given pressure difference
        :param pressure_difference:
        :param volume_flow:
        :return:
        """
        r = pressure_difference / (self.desired_volume_flow ** 2)
        # the resistance must be positive, the flow control can not increase pressure like a pump
        if r >= 0:
            return r
        else:
            return 0


class TempTJunctionModel(ResistanceModelInterface):
    def __init__(self, zeta, fluid_density):
        self.zeta = zeta
        self.fluid_density = fluid_density

    def calculate_r(self, pressure_difference, volume_flow):
        return ZetaModel(self.zeta, self.fluid_density).calculate_r(pressure_difference, volume_flow)


class NoResistance(ResistanceModelInterface):

    def calculate_r(self, pressure_difference, volume_flow):
        return 0
