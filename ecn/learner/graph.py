from .wire import require, token, validate_snapshot, validate_edits


class Graph:
    def __init__(self, vertices, edges):
        validate_snapshot(vertices, edges)
        self.vertices = {name: (kind, value) for name, kind, value in vertices}
        self.edges = set(map(tuple, edges))
        self.revision = 0

    def bind(self, x, y):
        token(x)
        token(y)
        require(x != y and x in self.vertices and y in self.vertices)

    def snapshot(self):
        return (
            [[name, *self.vertices[name]] for name in sorted(self.vertices)],
            [list(edge) for edge in sorted(self.edges)],
        )

    def features(self, x, y, scan=False):
        self.bind(x, y)
        if scan:
            vertices = {
                name: row for name, row in self.vertices.items() if name in (x, y)
            }
            edges = [edge for edge in self.edges if edge in ((x, y), (y, x))]
        else:
            vertices, edges = self.vertices, self.edges
        a, b = vertices[x]
        c, d = vertices[y]
        return a, c, b, d, int((x, y) in edges), int((y, x) in edges)

    def apply(self, x, y, edits):
        self.bind(x, y)
        validate_edits(edits)
        label = 0
        if edits:
            edit = edits[0]
            old, new = edit[-2:]
            if edit[0] == "bit":
                name = edit[1]
                require(name in (x, y) and self.vertices[name][1] == old)
                label = 1 if name == x else 2
                self.vertices[name] = (self.vertices[name][0], new)
            else:
                edge = tuple(edit[1:3])
                require(edge in ((x, y), (y, x)) and (edge in self.edges) == old)
                label = 3 if edge == (x, y) else 4
                if new:
                    self.edges.add(edge)
                else:
                    self.edges.remove(edge)
        self.revision += 1
        return label
