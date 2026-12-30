from .wire import require, token


def bit(value):
    require(type(value) is int and value in (0, 1))


class Graph:
    def __init__(self, vertices, edges):
        self.vertices = {}
        self.edges = set()
        self.revision = 0
        for row in vertices:
            require(type(row) is list and len(row) == 3)
            name, kind, value = row
            token(name)
            bit(kind)
            bit(value)
            require(name not in self.vertices)
            self.vertices[name] = (kind, value)
        for row in edges:
            require(type(row) is list and len(row) == 2)
            x, y = row
            self.bind(x, y)
            require((x, y) not in self.edges)
            self.edges.add((x, y))
        require(vertices == sorted(vertices) and edges == sorted(edges))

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
        require(type(edits) is list and len(edits) <= 1)
        label = 0
        if edits:
            edit = edits[0]
            require(type(edit) is list and len(edit) in (4, 5))
            old, new = edit[-2:]
            bit(old)
            bit(new)
            require(old != new)
            if edit[0] == "bit":
                name = edit[1]
                require(
                    len(edit) == 4 and name in (x, y) and self.vertices[name][1] == old
                )
                label = 1 if name == x else 2
                self.vertices[name] = (self.vertices[name][0], new)
            else:
                require(edit[0] == "edge" and len(edit) == 5)
                edge = tuple(edit[1:3])
                require(edge in ((x, y), (y, x)) and (edge in self.edges) == old)
                label = 3 if edge == (x, y) else 4
                if new:
                    self.edges.add(edge)
                else:
                    self.edges.remove(edge)
        self.revision += 1
        return label
