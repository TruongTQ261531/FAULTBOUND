"""One local pytest process, optionally tracing production lines by test."""

import json, sys
from pathlib import Path
import pytest


class Recorder:
    def __init__(self, tracer):
        self.tracer = tracer
        self.order = []
        self.calls = {}
        self.bad = set()
        self.collected = []

    def pytest_collection_finish(self, session):
        self.collected = [v.nodeid for v in session.items]

    def pytest_runtest_logstart(self, nodeid, location):
        self.order.append(nodeid)
        if self.tracer:
            self.tracer.switch_context(nodeid)

    def pytest_runtest_logfinish(self, nodeid, location):
        if self.tracer:
            self.tracer.switch_context("")

    def pytest_runtest_logreport(self, report):
        k = report.nodeid
        if report.when == "call" and not report.skipped:
            if k in self.calls:
                self.bad.add(k)
            self.calls[k] = [int(report.failed), round(report.duration * 10**9)]
        elif not report.passed:
            self.bad.add(k)


def run(code, tests, module, trace):
    root = Path.cwd().resolve()
    source = (root / code).resolve()
    tracer = None
    if trace == "trace":
        import coverage

        tracer = coverage.Coverage(
            config_file=False,
            data_file=None,
            include=[str(source) + ("/*" if source.is_dir() else "")],
        )
        tracer.start()
    rec = Recorder(tracer)
    rc = pytest.main(
        [
            "-c",
            "/dev/null",
            "--rootdir=.",
            "-p",
            "no:cacheprovider",
            "--tb=short",
            "-q",
            "--disable-warnings",
            tests,
        ],
        plugins=[rec],
    )
    if tracer:
        tracer.stop()
    if rc not in (0, 1) or not rec.collected or module not in sys.modules:
        raise RuntimeError(("collection/process", int(rc), module))
    origin = Path(sys.modules[module].__file__).resolve()
    if not origin.is_relative_to(source):
        raise RuntimeError("nonlocal module")
    if sorted(rec.collected) != sorted(rec.order) or len(set(rec.order)) != len(
        rec.order
    ):
        raise RuntimeError("incomplete or duplicate collection")
    lines = {}
    if tracer:
        data = tracer.get_data()
        for file in sorted(data.measured_files()):
            path = Path(file).resolve()
            if (
                not path.is_relative_to(source)
                or path.is_relative_to(root / tests)
                or path.suffix != ".py"
            ):
                continue
            for line, contexts in data.contexts_by_lineno(file).items():
                for ctx in contexts:
                    if ctx:
                        lines.setdefault(ctx, []).append(
                            [str(path.relative_to(root)), line]
                        )
    print(
        "\nF05_RESULT",
        json.dumps(
            dict(
                order=rec.order,
                calls={k: v for k, v in rec.calls.items() if k not in rec.bad},
                lines=lines,
            )
        ),
    )


if __name__ == "__main__":
    run(*sys.argv[1:])
