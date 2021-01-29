import networkx as nx
import matplotlib.pyplot as plt
from main import Node


class NetworkVisualizer():

    def __init__(self, network):
        self.network = network

    def show(self):
        print(self.network)

        G = nx.Graph()

        for n in network:
            G.add_node(n.id, p=f"{n.p:.2f}")

        stack = network.copy()
        while stack:
            node = stack.pop()
            if node.next:
                G.add_edge(node.id, node.next.id)

        labels = nx.get_node_attributes(G, "p")
        nx.draw(G, labels=labels)
        plt.show()


if __name__ == "__main__":

    s = Node.new_start_node(.1, 100000)
    s.p = 100000

    a = Node(s, None, 3, .3, 1000, 1e-3, 0.001, 0)
    s.next = a
    b = Node(a, None, 10, .4, 1000, 1e-3, 0.001, 0)
    a.next = b

    n = a
    while n:
        n.calc()
        print(n)
        n = n.next if n.next else None

    network = {s, a, b}

    NetworkVisualizer(network).show()
