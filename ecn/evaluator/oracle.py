class Oracle:
    """Independent public graph mirror with a coordinate-difference scorer."""

    def __init__(self, vertices, edges):
        self.vertices = {name: [kind, value] for name, kind, value in vertices}
        self.edges = set(map(tuple, edges))

    def edit(self, x, y, d):
        if d == 0:
            return []
        if d in (1, 2):
            name = (x, y)[d - 1]
            old = self.vertices[name][1]
            return [["bit", name, old, 1 - old]]
        edge = (x, y) if d == 3 else (y, x)
        old = int(edge in self.edges)
        return [["edge", *edge, old, 1 - old]]

    def observe(self, x, y, edits, d):
        if edits != self.edit(x, y, d):
            raise ValueError("inconsistent diff")
        if d in (1, 2):
            self.vertices[edits[0][1]][1] ^= 1
        elif d in (3, 4):
            self.edges.symmetric_difference_update([tuple(edits[0][1:3])])
        return (
            [[name, *self.vertices[name]] for name in sorted(self.vertices)],
            [list(edge) for edge in sorted(self.edges)],
        )

    def label(self, x, y, edits):
        for d in range(5):
            if self.edit(x, y, d) == edits:
                self.observe(x, y, edits, d)
                return d
        raise ValueError("invalid public diff")
