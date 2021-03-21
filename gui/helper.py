import math


class CoordTransform:

    def __init__(self, translation, scale, rotation):
        self.translation = translation
        self.scale = scale
        self.rotation = rotation

    def t(self, *args):
        transformed_args = []
        for i in range(0, len(args), 2):
            x = args[i]
            y = args[i + 1]
            # x dimension
            transformed_args.append(
                int(((x + self.translation[0]) * math.cos(self.rotation) - (y + self.translation[1]) * math.sin(
                    self.rotation)) * self.scale))
            # y dimension
            transformed_args.append(int(
                ((x + self.translation[0]) * math.sin(self.rotation) + (y + self.translation[1]) * math.cos(
                    self.rotation)) * self.scale))
        return tuple(transformed_args)

    def translate(self, offset):
        self.translation = (self.translation[0] + offset[0], self.translation[1] + offset[1])
