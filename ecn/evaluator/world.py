"""Private generator. Only public messages cross the session boundary."""

from hashlib import sha256
from struct import unpack

from .oracle import Oracle


class Stream:
    def __init__(self, master, name):
        self.prefix = master + name.encode("ascii") + b"\0"
        self.counter = 0
        self.words = iter(())

    def word(self):
        value = next(self.words, None)
        if value is None:
            digest = sha256(self.prefix + self.counter.to_bytes(8, "big")).digest()
            self.counter += 1
            self.words = iter(unpack(">8I", digest))
            value = next(self.words)
        return value

    def draw(self, m):
        if not 1 <= m <= 2**32:
            raise ValueError("invalid range")
        limit = 2**32 - 2**32 % m
        while (word := self.word()) >= limit:
            pass
        return word % m

    def token(self):
        return "".join(f"{self.word():08x}" for _ in range(4))


def schedule():
    for epoch in range(32):
        for phase in ("fit", "inner"):
            for i in range(8):
                yield phase, epoch * 8 + i, phase
    for i in range(64):
        yield "frozen", i, "frozen"
    for i in range(64):
        yield "adaptive", i, "fit" if i % 16 < 8 else "inner"


def micro_schedule():
    for i, size in enumerate((16, 64, 128)):
        for j, denominator in enumerate((16, 4)):
            for h in range(16):
                yield (
                    16 * (2 * i + j) + h,
                    size,
                    denominator,
                    ("ECN", "A2")[:: 1 if h % 2 == 0 else -1],
                )


class World:
    def __init__(self, master, rename=False):
        if len(master) != 32:
            raise ValueError("invalid master length")
        self.master = master
        self.rename = rename
        self.tokens = set()
        stream = Stream(master, "rules")
        self.rules = [
            (stream.draw(6), stream.draw(2), 1 + stream.draw(4)) for _ in range(8)
        ]

    def start(self, phase, index, size=16, denominator=4):
        prefix = f"{phase}/{index}/"
        ids = Stream(self.master, prefix + "ids")
        tokens = [ids.token() for _ in range(size + 1)]
        if self.rename:
            tokens = [f"{int(t, 16) ^ 1:032x}" for t in tokens]
        if len(set(tokens)) != len(tokens) or self.tokens.intersection(tokens):
            raise ValueError("identity collision")
        self.tokens.update(tokens)
        episode, *names = tokens
        graph = Stream(self.master, prefix + "graph")
        vertices = sorted([name, graph.draw(2), graph.draw(2)] for name in names)
        edges = sorted(
            [a, b]
            for a in names
            for b in names
            if a != b and graph.draw(denominator) == 0
        )
        reset = dict(
            version=1, kind="reset", episode=episode, vertices=vertices, edges=edges
        )
        return reset, self.events(
            Stream(self.master, prefix + "events"),
            names,
            Oracle(vertices, edges),
            episode,
        )

    def events(self, stream, names, graph, episode):
        for step in range(32):
            opcode = stream.draw(8)
            a = stream.draw(len(names))
            b = stream.draw(len(names) - 1)
            x, y = names[a], names[b + (b >= a)]
            stimulus = dict(
                version=1,
                kind="stimulus",
                episode=episode,
                step=step,
                revision=step,
                opcode=opcode,
                actor=x,
                target=y,
            )
            yield stimulus
            tx, bx = graph.vertices[x]
            ty, by = graph.vertices[y]
            f = (tx, ty, bx, by, (x, y) in graph.edges, (y, x) in graph.edges)
            j, bit, head = self.rules[opcode]
            intended = head if f[j] == bit else 0
            noise, label = stream.draw(20), stream.draw(5)
            d = label if noise == 0 else intended
            edits = graph.edit(x, y, d)
            graph.observe(x, y, edits, d)
            yield (
                d,
                dict(
                    version=1,
                    kind="observed",
                    episode=episode,
                    step=step,
                    revision=step,
                    post_revision=step + 1,
                    edits=edits,
                ),
            )
