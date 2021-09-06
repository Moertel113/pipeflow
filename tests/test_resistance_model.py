import unittest
from model import resistance_model
import math

fluid_density_air = 1.2041
fluid_dyn_viscosity_air = 1.825e-5


class TestZetaModel(unittest.TestCase):

    def test_1(self):
        # simple value
        model = resistance_model.ZetaModel({"zeta": 1, "diameter": 1}, fluid_density_air)

        self.assertAlmostEqual(0.976, model.calculate_r(pressure_difference=1, volume_flow=1), places=3)

    def test_2(self):
        # linear correlation
        model_a = resistance_model.ZetaModel({"zeta": 1, "diameter": 1}, fluid_density_air)
        model_b = resistance_model.ZetaModel({"zeta": 2, "diameter": 1}, fluid_density_air)

        self.assertAlmostEqual(model_a.calculate_r(pressure_difference=1, volume_flow=1) * 2,
                               model_b.calculate_r(pressure_difference=1, volume_flow=1))

    def test_3(self):
        # reverse
        model_a = resistance_model.ZetaModel({"zeta": 1, "diameter": 1}, fluid_density_air)
        model_b = resistance_model.ZetaModel({"zeta": 1, "diameter": 1}, fluid_density_air)

        self.assertAlmostEqual(model_a.calculate_r(pressure_difference=-1, volume_flow=-1),
                               model_b.calculate_r(pressure_difference=1, volume_flow=1))

    def test_4(self):
        # changing diameter
        model_a = resistance_model.ZetaModel({"zeta": 1, "diameter": 1}, fluid_density_air)
        model_b = resistance_model.ZetaModel({"zeta": 1, "diameter": 2}, fluid_density_air)

        self.assertGreater(model_a.calculate_r(pressure_difference=1, volume_flow=1),
                           model_b.calculate_r(pressure_difference=1, volume_flow=1))


class TestSplineZetaModel(unittest.TestCase):

    def test_spline_1(self):
        # empty
        with self.assertRaises(resistance_model.InvalidSplineDimensionsError):
            resistance_model.SplineZetaModel({"reynold_spline_values": [], "zeta_spline_values": []}, fluid_density_air,
                                             fluid_dyn_viscosity_air)

    def test_spline_2(self):
        # single spline
        with self.assertRaises(resistance_model.InvalidSplineDimensionsError):
            resistance_model.SplineZetaModel({"reynold_spline_values": [0], "zeta_spline_values": [1]},
                                             fluid_density_air, fluid_dyn_viscosity_air)

    def test_spline_3(self):
        # wrong dimension
        with self.assertRaises(resistance_model.InvalidSplineDimensionsError):
            resistance_model.SplineZetaModel(
                {"diameter": 1, "reynold_spline_values": [0, 0], "zeta_spline_values": [1]},
                fluid_density_air, fluid_dyn_viscosity_air)

    def test_spline_4(self):
        # simple spline
        model = resistance_model.SplineZetaModel(
            {"diameter": 1, "reynold_spline_values": [0, 1], "zeta_spline_values": [0, 1]},
            fluid_density_air, fluid_dyn_viscosity_air)

        x = [-1, 0, 0.5, 1, 2]
        y = [0.0, 0.0, 0.5849886123096018, 1.0, 1.0]

        self.assertEqual(y, [model.spline(i) for i in x])

    def test_calculate_r_1(self):
        model = resistance_model.SplineZetaModel(
            {"diameter": 1, "reynold_spline_values": [0, 1], "zeta_spline_values": [0, 1]},
            fluid_density_air, fluid_dyn_viscosity_air)

        self.assertAlmostEqual(0, model.calculate_r(pressure_difference=1, volume_flow=0))

    def test_calculate_r_2(self):
        model = resistance_model.SplineZetaModel(
            {"diameter": 1, "reynold_spline_values": [0, 1], "zeta_spline_values": [0, 1]},
            fluid_density_air, fluid_dyn_viscosity_air)

        self.assertAlmostEqual(1.0, model.calculate_r(pressure_difference=1, volume_flow=1), places=1)


class TestHagenPoisseuilleModel(unittest.TestCase):

    def lambda_test(self, length, diameter, roughness, volume_flow, debug=False):
        model = resistance_model.DarcyWeissbachModel(
            {"length": length, "diameter": diameter, "roughness": roughness},
            fluid_density=fluid_density_air,
            fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        if debug:
            print(
                f"Re:{(4 * volume_flow) / (math.pi * diameter ** 2) * diameter / fluid_dyn_viscosity_air}, d/k: {diameter / roughness}")
        return model._calculate_lambda(volume_flow)

    def test_lambda_1(self):
        # Re:139533.10079289455, d/k: 50.0, lambda: 0.049
        self.assertAlmostEqual(0.049, self.lambda_test(length=1, diameter=0.5, roughness=0.01, volume_flow=1), places=3)

    def test_lambda_2(self):
        # Re: 69766.55039644727, d/k: 100.0, lambda: 0.039
        self.assertAlmostEqual(0.039, self.lambda_test(length=1, diameter=1, roughness=0.01, volume_flow=1), places=3)

    def test_lambda_3(self):
        # Re:1395.3310079289456, d/k: 500.0, lambda: 0.046
        self.assertAlmostEqual(0.046, self.lambda_test(length=1, diameter=5, roughness=0.01, volume_flow=0.1), places=3)

    def test_lambda_4(self):
        # Re:348832.7519822364, d/k: 10000.0, lambda: 0.015
        self.assertAlmostEqual(0.015, self.lambda_test(length=1, diameter=1, roughness=0.0001, volume_flow=5), places=3)

    def test_lambda_5(self):
        # Re:348832.7519822364, d/k: 1000.0, lambda:0.020
        self.assertAlmostEqual(0.020, self.lambda_test(length=1, diameter=1, roughness=0.001, volume_flow=5), places=3)

    def test_1(self):
        # default pipe
        model = resistance_model.DarcyWeissbachModel({"length": 1, "diameter": 1, "roughness": 0.001},
                                                     fluid_density=fluid_density_air,
                                                     fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        self.assertAlmostEqual(0.037, model.calculate_r(pressure_difference=0.1, volume_flow=1), places=3)

    def test_2(self):
        # double length
        model_a = resistance_model.DarcyWeissbachModel({"length": 1, "diameter": 1, "roughness": 0.001},
                                                       fluid_density=fluid_density_air,
                                                       fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        model_b = resistance_model.DarcyWeissbachModel({"length": 2, "diameter": 1, "roughness": 0.001},
                                                       fluid_density=fluid_density_air,
                                                       fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        # the resistance should double
        self.assertEqual(model_a.calculate_r(pressure_difference=1, volume_flow=1) * 2,
                         model_b.calculate_r(pressure_difference=0.1, volume_flow=1))

    def test_3(self):
        # double diameter
        model_a = resistance_model.DarcyWeissbachModel({"length": 1, "diameter": 1, "roughness": 0.001},
                                                       fluid_density=fluid_density_air,
                                                       fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        model_b = resistance_model.DarcyWeissbachModel({"length": 1, "diameter": 2, "roughness": 0.001},
                                                       fluid_density=fluid_density_air,
                                                       fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        # the resistance should decrease
        self.assertGreater(model_a.calculate_r(pressure_difference=1, volume_flow=1),
                           model_b.calculate_r(pressure_difference=1, volume_flow=1))

    def test_4(self):
        # lower roughness
        model_a = resistance_model.DarcyWeissbachModel({"length": 1, "diameter": 1, "roughness": 0.001},
                                                       fluid_density=fluid_density_air,
                                                       fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        model_b = resistance_model.DarcyWeissbachModel({"length": 1, "diameter": 1, "roughness": 0.0001},
                                                       fluid_density=fluid_density_air,
                                                       fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        # the resistance should decrease
        self.assertGreater(model_a.calculate_r(pressure_difference=1, volume_flow=5),
                           model_b.calculate_r(pressure_difference=1, volume_flow=5))

    def test_5(self):
        # reverse flow
        model_a = resistance_model.DarcyWeissbachModel({"length": 1, "diameter": 1, "roughness": 0.001},
                                                       fluid_density=fluid_density_air,
                                                       fluid_dyn_viscosity=fluid_dyn_viscosity_air)
        # the resistance should decrease
        self.assertAlmostEqual(model_a.calculate_r(pressure_difference=1, volume_flow=-1),
                               model_a.calculate_r(pressure_difference=1, volume_flow=1))


if __name__ == "__main__":
    unittest.main()
