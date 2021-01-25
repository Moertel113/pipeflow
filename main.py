import math


class Node:

    def __init__(self, inflow, outflow, length, diameter, l, density, volume_flow=None):
        self.inflow = inflow
        self.outflow = outflow
        self.length = length
        self.volume_flow = self.inflow.volume_flow if not volume_flow else volume_flow
        self.diameter = diameter
        self.l = l
        self.density = density

        self.velocity = None
        self.hyd_r = None
        self.p = None


    def calc(self):

        self.velocity = self.volume_flow/(4*math.pi*(.5*self.diameter)**2)
        self.hyd_r = (self.l * 8 * self.density * self.length) / (math.pi ** 2 * self.diameter ** 5)
        self.p = self.inflow.p - self.hyd_r * self.volume_flow ** 2

    def __str__(self):
        return f"p:{self.p}, v_flow:{self.volume_flow}, velocity:{self.velocity}"


if __name__ == "__main__":

    s = Node(None, None, 10, .3, 64 / 5000, 1000, volume_flow=.1)
    s.p = 100000

    a = Node(s, None, 10, .3, 64 / 5000, 1000)
    s.outflow = a
    b = Node(a, None, 10, .4, 64 / 5000, 1000)
    a.outflow = b

    n = a
    while (n):
        n.calc()
        print(n)
        n = n.outflow if n.outflow else None
