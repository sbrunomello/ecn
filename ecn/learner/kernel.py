import json
from dataclasses import astuple

from .controls import Control
from .graph import Graph
from .model import Model, Row
from .wire import decode, encode, require


class Kernel:
    def __init__(self, method, phase):
        require(
            method
            in ("ECN", "A0", "A1", "A2", "A3", "A4", "B0", "B1", "B2", "B3", "B4")
        )
        self.model = Control(method) if method.startswith("B") else Model(method)
        self.block = 0
        self.forecast = None
        self.paired = None
        self.credit = None
        self.graph_reads = 0
        self.method = method
        self.phase = phase
        self.graph = None
        self.closed = True
        self.episode = None
        self.pending = None
        self.last = None
        self.version = 0
        self.set_phase(phase)

    def set_phase(self, phase):
        require(self.closed and phase in ("fit", "inner", "frozen"))
        require(phase == self.phase or (self.block == 0 and self.phase != "frozen"))
        self.phase = phase

    def row(self, label):
        msg = self.pending
        pair = msg["actor"], msg["target"]
        self.graph_reads += (
            len(self.graph.vertices) + len(self.graph.edges)
            if self.method == "A2"
            else 4
        )
        return Row(
            msg["opcode"],
            self.graph.features(*pair, scan=self.method == "A2"),
            pair,
            label,
            f"{self.episode}/{msg['step']}",
        )

    def learn(self, row):
        model = self.model
        if self.phase == "frozen":
            return
        if self.phase == "fit":
            if isinstance(model, Control):
                model.update(row)
            else:
                self.credit = model.update(row, self.forecast)
        elif self.paired:
            model.validate(row, self.paired)
        if isinstance(model, Model) and self.method != "A0":
            self.block += 1
            if self.block == 256:
                if self.phase == "fit":
                    model.nominate()
                else:
                    model.finish()
                self.block = 0
        self.version += 1

    def receive(self, raw):
        msg = decode(raw)
        kind = msg["kind"]
        if self.last and encode(self.last[0]) == encode(msg):
            return encode(self.last[1])
        base = dict(version=1, episode=msg["episode"])
        if kind == "reset":
            require(self.closed and self.episode != msg["episode"])
            self.graph = Graph(msg["vertices"], msg["edges"])
            self.closed = False
            self.episode = msg["episode"]
            self.last = None
            return b""
        require(not self.closed and self.episode == msg["episode"])
        rev = self.graph.revision
        if kind == "end":
            require(self.pending is None and rev == 32)
            if self.method == "B4" and self.phase == "fit":
                self.model.select()
                self.version += 1
            self.closed = True
            return b""
        require(
            kind in ("stimulus", "observed") and msg["step"] == msg["revision"] == rev
        )
        if kind == "stimulus":
            require(self.pending is None)
            self.graph.bind(msg["actor"], msg["target"])
            self.pending = msg
            self.credit = None
            self.paired = None
            row = self.row(0)
            if isinstance(self.model, Model):
                self.forecast = self.model.predict(row)
                p = self.forecast[0]
                if self.phase == "inner" and self.model.shadow:
                    self.paired = [p, self.model.shadow.predict(row)[0]]
            else:
                p = self.model.predict(row)
            response = dict(
                base,
                kind="forecast",
                step=rev,
                revision=rev,
                checkpoint=self.version,
                probabilities=p,
            )
        else:
            require(self.pending is not None and msg["post_revision"] == rev + 1)
            reads = self.graph_reads
            row = self.row(0)
            try:
                label = self.graph.apply(*row.pair, msg["edits"])
            except ValueError:
                self.graph_reads = reads
                raise
            self.learn(Row(row.opcode, row.f, row.pair, label, row.evidence))
            self.pending = None
            self.forecast = None
            self.paired = None
            response = dict(
                base, kind="ack", step=rev, revision=rev + 1, knowledge=self.version
            )
        self.last = [msg, response]
        return encode(response)

    def state(self):
        model = self.model
        if isinstance(model, Control):
            return dict(
                counts=model.counts,
                cells=sorted(model.cells.items()),
                weights=model.weights,
                selectors=model.selectors,
                work=model.work,
            )
        return dict(
            background=model.background,
            active=sorted(model.active.items()),
            usage=sorted(model.usage.items()),
            origin=sorted(model.origin.items()),
            overflow=model.overflow,
            ring=[astuple(r) for r in model.ring],
            provisional=sorted(model.provisional.items()),
            nominee=model.nominee,
            retire=model.retire,
            gains=model.gains,
            sizes=model.sizes,
            matched=model.matched,
            delta=model.delta,
            shadow=sorted(model.shadow.active.items()) if model.shadow else None,
        )

    def knowledge(self):
        return encode(self.state())

    def checkpoint(self):
        graph = [*self.graph.snapshot(), self.graph.revision] if self.graph else None
        return encode(
            dict(
                method=self.method,
                phase=self.phase,
                closed=self.closed,
                graph=graph,
                episode=self.episode,
                pending=self.pending,
                last=self.last,
                knowledge=self.version,
                block=self.block,
                state=self.state(),
                audit=self.model.audit,
                work=self.model.work,
                graph_reads=self.graph_reads,
                shadow_work=self.model.shadow.work
                if isinstance(self.model, Model) and self.model.shadow
                else None,
            )
        )

    @classmethod
    def restore(cls, raw):
        state = json.loads(raw)
        kernel = cls(state["method"], state["phase"])
        kernel.closed = state["closed"]
        kernel.episode = state["episode"]
        kernel.pending = state["pending"]
        kernel.last = state["last"]
        kernel.version = state["knowledge"]
        kernel.block = state["block"]
        kernel.graph_reads = state.get("graph_reads", 0)
        model = kernel.model
        data = state["state"]
        model.audit = state["audit"]
        model.work = state["work"]
        if isinstance(model, Control):
            model.cells = {tuple(k): v for k, v in data.pop("cells")}
            model.selectors = list(map(tuple, data.pop("selectors")))
        else:
            for field in ("active", "origin", "usage", "provisional"):
                setattr(model, field, {tuple(k): v for k, v in data.pop(field)})
            model.ring = [
                Row(o, tuple(f), tuple(pair), d, e)
                for o, f, pair, d, e in data.pop("ring")
            ]
            for field in ("nominee", "retire"):
                value = data.pop(field)
                setattr(model, field, tuple(value) if value else None)
            shadow = data.pop("shadow")
            if shadow:
                model.shadow = Model(model.method)
                model.shadow.work = state["shadow_work"]
                model.shadow.active = {tuple(k): v for k, v in shadow}
                model.shadow.background = data["background"].copy()
                model.shadow.rebuild()
            model.rebuild()
        for name, value in data.items():
            setattr(model, name, value)
        if state["graph"]:
            vertices, edges, revision = state["graph"]
            kernel.graph = Graph(vertices, edges)
            kernel.graph.revision = revision
        if kernel.pending and isinstance(model, Model):
            saved_work = model.work.copy()
            saved_reads = kernel.graph_reads
            row = kernel.row(0)
            kernel.graph_reads = saved_reads
            kernel.forecast = model.predict(row)
            model.work = saved_work
            require(kernel.forecast[0] == kernel.last[1]["probabilities"])
            if kernel.phase == "inner" and model.shadow:
                saved_work = model.shadow.work.copy()
                kernel.paired = [kernel.forecast[0], model.shadow.predict(row)[0]]
                model.shadow.work = saved_work
        return kernel
