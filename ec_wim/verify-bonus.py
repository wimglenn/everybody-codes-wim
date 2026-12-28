"""
Run one puzzle script against all of its bonus inputs, in parallel, and verify
the answers, with a live per-input display.

    python verify_bonus.py ec2025/q03.py
    python verify_bonus.py ec2025/q03.py -n 10    # only the first 10 inputs
    python verify_bonus.py ec2025/q03.py -j 4     # 4 worker processes
    python verify_bonus.py ec2025/q03.py --fresh  # new process for every input
    python verify_bonus.py ec2025/q03.py --cov    # also record coverage

For each bonus input, a worker process replaces `ecd.data` with a dict shaped
like the bonus inputs ({"1": str, "2": str, "3": str}), executes the script
in-process via runpy, and compares its "Part N: <answer>" lines against the
expected answers.  The patch is always undone afterwards.

On a terminal, one line per input is shown immediately (expected answers
included) and updated in place: queued rows are dimmed, running rows get a
spinner and a running clock, finished parts get a check mark or a cross.

With --cov, coverage of the solve is added to the existing .coverage file
(settings come from .coveragerc).  Tracing makes the timings slower.
"""

import argparse
import ast
import concurrent.futures as cf
import contextlib
import fcntl
import gc
import io
import itertools as it
import multiprocessing as mp
import os
import queue
import resource
import runpy
import shutil
import sys
import tempfile
import time
from concurrent.futures.process import BrokenProcessPool
from pathlib import Path

import ecd

PARTS = ("1", "2", "3")
MAX_ANSWER = 24  # widest expected-answer column before it gets clipped
FRAME = 0.1  # seconds between redraws

ok = "✅"
wrong = "❌"
yellow = "\x1b[33m"
red = "\x1b[31m"
dim = "\x1b[2m"
reset = "\x1b[0m"


def fmt(cs):
    """
    Yellow at >= 10s, red at >= 60s.
    Padding is applied before the color codes so columns stay aligned.
    """
    text = f"{cs / 100:6.2f}s"
    if cs >= 6000:
        return f"{red}{text}{reset}"
    if cs >= 1000:
        return f"{yellow}{text}{reset}"
    return text


# --------------------------------------------------------------------------
# worker side
# --------------------------------------------------------------------------

_MISSING = object()


@contextlib.contextmanager
def patched_attr(obj, name, value):
    """
    Temporarily set `obj.name = value`, then restore exactly what was there.

    Deliberately avoids `getattr` on the way in: if `ecd.data` is provided by a
    module-level `__getattr__`, reading the "original" would trigger the real
    (possibly expensive or failing) lookup.  If the attribute wasn't in the
    module's __dict__ to begin with, it is removed again on exit so the
    original lookup behaviour comes back.
    """
    ns = vars(obj)
    old = ns.get(name, _MISSING)
    setattr(obj, name, value)
    try:
        yield
    finally:
        if old is _MISSING:
            ns.pop(name, None)
        else:
            setattr(obj, name, old)


class PartTimer(io.TextIOBase):
    """
    A stdout replacement that watches for "Part N: result" lines and stamps
    each with the time since the previous one (or since construction).
    `on_part(part, result, seconds)` is called as each one arrives.
    """

    def __init__(self, on_part=None):
        self.on_part = on_part
        self.buf = ""
        self.results = {}  # part -> (result string, seconds)
        self.cpu = {}  # part -> CPU seconds this process burned meanwhile
        self.mark = time.perf_counter()
        self.cpu_mark = time.process_time()

    def writable(self):
        return True

    def write(self, s):
        self.buf += s
        *lines, self.buf = self.buf.split("\n")
        for line in lines:
            self._line(line)
        return len(s)

    def finish(self):
        """Handle a final line that had no trailing newline."""
        if self.buf:
            self._line(self.buf)
            self.buf = ""

    def _line(self, line):
        if not line.startswith("Part "):
            return
        part, _, result = line[5:].partition(":")
        part, result = part.strip(), result.strip()
        if part in PARTS and part not in self.results:
            now = time.perf_counter()
            cpu_now = time.process_time()
            secs = now - self.mark
            self.results[part] = (result, secs)
            self.cpu[part] = cpu_now - self.cpu_mark
            self.mark, self.cpu_mark = now, cpu_now
            if self.on_part:
                self.on_part(part, result, secs)


def major_faults():
    """Major page faults so far in this process (reads from disk/swap)."""
    return resource.getrusage(resource.RUSAGE_SELF).ru_majflt if resource else 0


def peak_rss_mb():
    if not resource:
        return 0.0
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return rss / (2**20 if sys.platform == "darwin" else 2**10)  # bytes vs KiB


def run_once(path, data, on_part=None):
    """
    Execute the script once with `ecd.data` patched to `data`.
    Returns (results, error, info): results maps part -> (answer, seconds);
    info holds per-part CPU seconds and some process diagnostics.

    stdout is parsed for "Part N:" lines; stderr is swallowed so that stray
    debug output from workers can't garble the live display.
    """
    out = PartTimer(on_part)
    err = None
    faults_before = major_faults()
    with contextlib.ExitStack() as stack:
        stack.enter_context(patched_attr(ecd, "data", data))
        stack.enter_context(patched_attr(sys, "argv", [str(path)]))
        # mimic `python path/to/script.py`: script's directory is on sys.path
        stack.enter_context(patched_attr(sys, "path", [str(path.parent), *sys.path]))
        stack.enter_context(contextlib.redirect_stdout(out))
        stack.enter_context(contextlib.redirect_stderr(io.StringIO()))
        if _cov is not None:
            _cov.start()
            stack.callback(_cov.stop)
            out.mark = time.perf_counter()  # don't bill startup to Part 1
            out.cpu_mark = time.process_time()
        try:
            runpy.run_path(str(path), run_name="__main__")
        except SystemExit as e:
            if e.code not in (None, 0):
                err = f"SystemExit({e.code!r})"
        except Exception as e:
            err = f"{type(e).__name__}: {e}"
    out.finish()
    if _cov is not None:
        # after every input, so a later crash or Ctrl-C can't lose this one
        _cov.save()
    # runpy hands back the script's globals, and every function defined there
    # points back at them (globals -> function -> globals).  Without an
    # explicit collection that cycle, and any big data the script built at
    # module level, lingers until some later GC pass, so a reused worker
    # accumulates roughly one input's worth of memory per run.
    gc.collect()
    info = {
        "cpu": out.cpu,
        "majflt": major_faults() - faults_before,
        "rss_mb": peak_rss_mb(),
        "pid": os.getpid(),
    }
    return out.results, err, info


_events = None  # set in each worker by _init_worker
_cov = None  # likewise, only with --cov


def _init_worker(events, cov_file=None):
    global _events, _cov
    _events = events
    if cov_file:
        import coverage

        # data_suffix: every process writes its own file, merged by the parent
        _cov = coverage.Coverage(data_file=cov_file, data_suffix=True)


def work(path, i, data):
    """Top-level (picklable) entry point executed inside a worker process."""

    def emit(*msg):
        if _events is not None:
            _events.put(msg)

    emit("start", i, time.time())
    results, err, info = run_once(
        path,
        data,
        on_part=lambda p, r, s: emit("part", i, p, r, s, time.time()),
    )
    return i, results, err, info


# --------------------------------------------------------------------------
# coverage
# --------------------------------------------------------------------------


@contextlib.contextmanager
def file_lock(path):
    """Exclusive inter-process lock"""
    with open(path, "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)  # released when f is closed
        yield


@contextlib.contextmanager
def coverage_session(enabled):
    """
    Yield the data file path workers should write to (None if disabled), and
    on the way out, however we leave, append what they wrote to .coverage.
    """
    if not enabled:
        yield None
        return
    try:
        import coverage
    except ImportError:
        sys.exit("--cov needs the coverage package (pip install coverage)")

    cov = coverage.Coverage()
    if not cov.get_option("run:include"):
        sys.exit("--cov: no [run] include setting; run from the .coveragerc directory")
    # absolute, in case a solution changes directory
    target = Path(cov.get_option("run:data_file")).resolve()

    # A private directory per run, so that runners working at the same time
    # (or leftover .coverage.* files) don't get mixed up.
    tmp = Path(tempfile.mkdtemp(prefix="verify-cov-"))
    try:
        yield str(tmp / target.name)
    finally:
        try:
            with file_lock(f"{target}-lock"):
                merged = coverage.Coverage(data_file=str(target))
                merged.load()  # keep what's already there (like `run -a`)
                if any(tmp.iterdir()):
                    merged.combine([str(tmp)])
                    merged.save()
        except Exception as e:
            print(f"coverage not merged ({e}); raw data kept in {tmp}", file=sys.stderr)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


# --------------------------------------------------------------------------
# display
# --------------------------------------------------------------------------


class Row:
    """What the main process knows about one input."""

    def __init__(self):
        self.start = None  # when a worker picked it up (None: still queued)
        self.mark = None  # when the part currently running started
        self.parts = {}  # part -> (result, seconds)
        self.err = None
        self.done = False
        self.cpu = {}  # part -> CPU seconds (from the worker's own accounting)
        self.majflt = 0  # major page faults during the run (swapping?)
        self.rss_mb = 0.0  # worker's peak memory when the run ended
        self.pid = None


def oneline(s):
    return str(s).replace("\n", " ")


def clip(s, width):
    return s if len(s) <= width else s[: width - 1] + "…"


class Table:
    def __init__(self, label, answers, total):
        self.label = label
        self.answers = answers
        self.total = total
        self.rows = [Row() for _ in range(total)]
        self.iw = max(3, len(str(total)))
        self.widths = {
            p: min(MAX_ANSWER, max(len(oneline(answers[p][i])) for i in range(total)))
            for p in PARTS
        }
        self.n_done = 0
        self.n_bad = 0

    def expected(self, p, i):
        return str(self.answers[p][i])

    def row_ok(self, i):
        row = self.rows[i]
        return not row.err and all(
            p in row.parts and row.parts[p][0] == self.expected(p, i) for p in PARTS
        )

    def finish(self, i, results, err, info=None):
        """Record the authoritative outcome of input i."""
        row = self.rows[i]
        if row.done:
            return
        if results is not None:
            row.parts = dict(results)
        row.err = err
        if info:
            row.cpu = info["cpu"]
            row.majflt = info["majflt"]
            row.rss_mb = info["rss_mb"]
            row.pid = info["pid"]
        row.done = True
        self.n_done += 1
        if not self.row_ok(i):
            self.n_bad += 1

    def handle(self, event):
        """Apply a live progress event from a worker (display only)."""
        kind, i, *rest = event
        row = self.rows[i]
        if row.done:
            return
        if kind == "start":
            row.start = row.mark = rest[0]
        elif kind == "part":
            p, result, secs, ts = rest
            if row.start is None:
                row.start = ts - secs
            row.parts.setdefault(p, (result, secs))
            row.mark = ts

    def header(self):
        cells = [f"{'Part ' + p:<{self.widths[p] + 11}}" for p in PARTS]
        return " " * (self.iw + 3) + "  ".join(cells)

    def cell(self, p, i, row, now, spin, dim_pending):
        # Every cell is 11 columns wider than its answer column:
        # glyph (2) + space + answer + space + time (7).
        width = self.widths[p]
        exp = self.expected(p, i)
        shown = clip(oneline(exp), width)
        if p in row.parts:
            got, secs = row.parts[p]
            t = fmt(round(secs * 100))
            if got == exp:
                return f"{ok} {shown:<{width}} {t}"
            detail = f"({got=} expected={exp!r})"
            # detail = got
            return f"{wrong} {detail:<{width}} {t}"
        if row.done:  # the script never printed this part
            detail = f"(got=None expected={exp!r})"
            # detail = "None"
            return f"{wrong} {detail:<{width}} {'':7}"
        if row.start is not None and p == next(q for q in PARTS if q not in row.parts):
            return f"{spin}  {shown:<{width}} {fmt(round((now - row.mark) * 100))}"
        text = f"   {shown:<{width}} {'':7}"
        return f"{dim}{text}{reset}" if dim_pending else text

    def line(self, i, now, spin):
        row = self.rows[i]
        queued = row.start is None and not row.parts and not row.done
        cells = [self.cell(p, i, row, now, spin, not queued) for p in PARTS]
        text = f"#{i + 1:0{self.iw}d}  " + "  ".join(cells)
        if row.done:
            if row.err:
                text += f"  {red}crashed: {row.err}{reset}"
            else:
                total = sum(secs for _, secs in row.parts.values())
                text += f"  (total {fmt(round(total * 100))})"
        return f"{dim}{text}{reset}" if queued else text


class Screen:
    """Redraws a block of lines in place (a no-op when not on a terminal)."""

    def __init__(self, enabled):
        self.enabled = enabled
        self.height = 0
        self.prev = []

    def _write(self, s):
        sys.stdout.write(s)
        sys.stdout.flush()

    def start(self):
        if self.enabled:
            self._write("\x1b[?25l\x1b[?7l")  # hide cursor, disable line wrap

    def stop(self):
        if self.enabled:
            self._write("\x1b[?7h\x1b[?25h")  # re-enable wrap, show cursor

    def draw(self, lines):
        if not self.enabled:
            return
        if self.height != len(lines):
            # first frame, or the window size changed: repaint everything
            up = f"\x1b[{self.height}A" if self.height else ""
            body = "".join(f"\r{line}\x1b[K\n" for line in lines)
            self._write(up + body + "\x1b[J")
        else:
            # Most rows are static, so only rewrite the lines that changed;
            # repainting ~100 lines ten times a second keeps the terminal busy.
            out, cur = [], self.height  # cursor starts below the block
            for j, line in enumerate(lines):
                if line == self.prev[j]:
                    continue
                step = j - cur
                if step < 0:
                    out.append(f"\x1b[{-step}A")
                elif step > 0:
                    out.append(f"\x1b[{step}B")
                out.append(f"\r{line}\x1b[K")
                cur = j
            if out:
                out.append(f"\x1b[{self.height - cur}B\r")
                self._write("".join(out))
        self.height = len(lines)
        self.prev = list(lines)

    def clear(self):
        if self.enabled and self.height:
            self._write(f"\x1b[{self.height}A\r\x1b[J")
            self.height = 0
            self.prev = []


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------


def kill_workers(executor):
    """Stop the pool immediately, including workers in the middle of a task."""
    if hasattr(executor, "kill_workers"):  # Python 3.14+
        executor.kill_workers()
        return
    # `shutdown()` clears `_processes`, so grab the handles first.
    procs = list((getattr(executor, "_processes", None) or {}).values())
    executor.shutdown(wait=False, cancel_futures=True)
    for proc in procs:
        proc.kill()


def ranges(indices):
    """[72, 73, 74, 90] -> '#73-#75, #91' (1-based, like the display)."""
    nums = sorted(indices)
    spans, lo = [], nums[0]
    for prev, cur in zip(nums, nums[1:] + [None]):
        if cur != prev + 1 if cur is not None else True:
            spans.append((lo, prev))
            lo = cur
    return ", ".join(
        f"#{a + 1}" if a == b else f"#{a + 1}-#{b + 1}" for a, b in spans
    )


def default_jobs():
    count = getattr(os, "process_cpu_count", os.cpu_count)()
    return count or 1


def main():
    global yellow, red, dim, reset

    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("script", type=Path, help="e.g. ec2025/q03.py")
    parser.add_argument("-n", type=int, help="only run the first N inputs")
    parser.add_argument(
        "-j", "--jobs", type=int, default=default_jobs(), help="worker processes"
    )
    parser.add_argument(
        "--fresh",
        action="store_true",
        help="use a brand-new process for every input (slower, but no state "
        "can leak between inputs; needs Python 3.11+)",
    )
    parser.add_argument(
        "--cov",
        action="store_true",
        help="append line and branch coverage of the solutions to .coverage",
    )
    args = parser.parse_args()

    path = args.script.resolve()
    if not path.exists():
        sys.exit(f"{path} not found")
    doc = ast.get_docstring(ast.parse(path.read_text()))
    if doc:
        print(doc, end="\n\n")

    event = int(path.parent.name[2:])
    quest = int(path.name[1:-3])
    label = f"{path.parent.name}/{path.name}"

    inputs, answers = ecd.get_bonus(quest=quest, event=event)
    total = min(len(d[p]) for d in (inputs, answers) for p in PARTS)
    if args.n is not None:
        total = min(total, args.n)
    jobs = max(1, min(args.jobs, total))

    live = sys.stdout.isatty()
    if not live:
        yellow = red = dim = reset = ""

    # The queue must come from the same context as the pool.
    if args.fresh:
        if sys.version_info < (3, 11):
            parser.error("--fresh needs Python 3.11+ (max_tasks_per_child)")
        ctx = mp.get_context("spawn")
    else:
        ctx = mp.get_context()
    events = ctx.Queue()
    pool_kwargs = {
        "max_workers": jobs,
        "mp_context": ctx,
        "initializer": _init_worker,
    }
    if args.fresh:
        pool_kwargs["max_tasks_per_child"] = 1

    table = Table(label, answers, total)
    screen = Screen(live)
    spinner = it.cycle(r"\|/-")
    t0 = time.time()
    load_peak = 0.0

    def draw_frame():
        now = time.time()
        rows = table.rows
        lines_avail = shutil.get_terminal_size().lines
        # header + status + one spare line must fit, or the cursor math breaks
        window = max(1, min(total, lines_avail - 3))
        running = [i for i, r in enumerate(rows) if r.start is not None and not r.done]
        first = running[0] if running else next(
            (i for i, r in enumerate(rows) if not r.done), 0
        )
        start = max(0, min(first, total - window))
        spin = next(spinner)
        lines = [table.header()]
        lines += [table.line(i, now, spin) for i in range(start, start + window)]
        status = (
            f"{label}  {table.n_done}/{total} done  {len(running)} running"
            f"  {table.n_bad} failed  {fmt(round((now - t0) * 100))}"
        )
        if window < total:
            status += f"   (showing {start + 1}-{start + window}; window follows the running inputs)"
        lines.append(status)
        screen.draw(lines)

    with coverage_session(args.cov) as cov_file:
        pool_kwargs["initargs"] = (events, cov_file)
        screen.start()
        try:
            draw_frame()  # every input and its expected answers, immediately
            executor = cf.ProcessPoolExecutor(**pool_kwargs)
            try:
                futures = {
                    executor.submit(work, path, i, {p: inputs[p][i] for p in PARTS}): i
                    for i in range(total)
                }
                pending = set(futures)
                last_draw = last_load = time.time()
                while table.n_done < total:
                    # live progress events (display only)
                    try:
                        table.handle(events.get(timeout=FRAME))
                        while True:
                            table.handle(events.get_nowait())
                    except queue.Empty:
                        pass
                    # authoritative results (and worker failures)
                    for fut in [f for f in pending if f.done()]:
                        pending.discard(fut)
                        info = None
                        try:
                            _, results, err, info = fut.result()
                        except BrokenProcessPool:
                            # One killed worker breaks the whole pool and every
                            # pending input then fails, so this one may only be
                            # collateral damage.
                            results, err = None, "worker pool broke (a worker was killed, OOM?)"
                        except Exception as e:  # e.g. unpicklable result
                            results, err = None, f"{type(e).__name__}: {e}"
                        table.finish(futures[fut], results, err, info)
                    if time.time() - last_draw >= FRAME:
                        draw_frame()
                        last_draw = time.time()
                    if time.time() - last_load >= 2.0:
                        last_load = time.time()
                        load_peak = max(load_peak, os.getloadavg()[0])
            except KeyboardInterrupt:
                kill_workers(executor)
                screen.clear()
                screen.stop()
                print(f"{label}: interrupted after {table.n_done}/{total} inputs")
                sys.exit(130)
            else:
                executor.shutdown()
            screen.clear()
        finally:
            screen.stop()
    wall = time.time() - t0

    # ---- final, static output: the whole table, then the summary ----
    now = time.time()
    print(table.header())
    for i in range(total):
        print(table.line(i, now, " "))
    print()

    passed = dict.fromkeys(PARTS, 0)
    times = {p: [] for p in PARTS}  # (seconds, index)
    crashes = 0
    for i, row in enumerate(table.rows):
        crashes += bool(row.err)
        for p in PARTS:
            got, secs = row.parts.get(p, (None, None))
            if secs is not None:
                times[p].append((secs, i))
            if got == table.expected(p, i):
                passed[p] += 1

    busy = sum(s for p in PARTS for s, _ in times[p])
    print(
        f"{label}: {total} inputs in {fmt(round(wall * 100))}"
        f"  ({jobs} workers, {fmt(round(busy * 100))} summed script time)"
    )
    for p in PARTS:
        glyph = ok if passed[p] == total else wrong
        line = f"  Part {p}: {glyph} {passed[p]:3}/{total}"
        if times[p]:
            ts = [s for s, _ in times[p]]
            slowest, at = max(times[p])
            line += (
                f"   avg {fmt(round(sum(ts) / len(ts) * 100))}"
                f"   max {fmt(round(slowest * 100))} (#{at + 1})"
            )
        print(line)
    if crashes:
        print(f"  {wrong} {crashes} run(s) crashed")

    # Compare CPU time with wall time.  If a part took much longer than the CPU
    # time its worker burned, the code wasn't slow: the process wasn't getting
    # a CPU (or was swapped out / blocked).
    cpu_total = sum(sum(row.cpu.values()) for row in table.rows)
    if busy:
        print(
            f"  while running, each worker got {cpu_total / busy:.0%} of a CPU"
            f" ({cpu_total:.0f}s CPU in {busy:.0f}s wall)"
        )
    if load_peak:
        print(f"  load average peaked at {load_peak:.1f} ({jobs} workers)")

    for p in PARTS:
        hits = [
            (i, row)
            for i, row in enumerate(table.rows)
            if p in row.parts
            and p in row.cpu
            and row.parts[p][1] >= 2.0
            and row.cpu[p] < 0.5 * row.parts[p][1]
        ]
        if not hits:
            continue
        pids = {row.pid for _, row in hits}
        faults = sum(row.majflt for _, row in hits)
        if len(hits) >= 3 and len(pids) >= max(2, jobs // 2):
            # many workers starved at the same time: a machine-wide problem
            wall = sum(row.parts[p][1] for _, row in hits)
            cpu = sum(row.cpu[p] for _, row in hits)
            starts = [row.start - t0 for _, row in hits if row.start]
            when = f", starting ~{min(starts):.0f}s into the run" if starts else ""
            more = f"; {faults} major page faults" if faults else ""
            print(
                f"  ⚠ Part {p}, {ranges(i for i, _ in hits)} ({len(hits)} inputs):"
                f" ran at {cpu / wall:.0%} of a CPU"
                f" ({wall / len(hits):.1f}s wall vs {cpu / len(hits):.1f}s CPU on"
                f" average) on {len(pids)} workers at once{when}{more}."
            )
            print(
                "    Every worker was starved together, which points at the machine"
                " (thermal/power throttling,\n    or other programs using the CPU),"
                " not at the script or at one stuck worker."
            )
        else:
            print(
                f"  ⚠ Part {p}: {len(hits)} run(s) spent most of their wall time"
                " not computing (worker starved, swapped out or blocked):"
            )
            for i, row in hits:
                wall = row.parts[p][1]
                extra = f", {row.majflt} major page faults" if row.majflt else ""
                print(
                    f"    #{i + 1}: {fmt(round(wall * 100))} wall,"
                    f" {row.cpu[p]:.2f}s CPU{extra} (pid {row.pid})"
                )
    if resource:
        peak = max(range(total), key=lambda i: table.rows[i].rss_mb)
        print(
            f"  peak worker memory: {table.rows[peak].rss_mb:,.0f} MB (#{peak + 1}),"
            f" x{jobs} workers"
        )

    sys.exit(0 if all(passed[p] == total for p in PARTS) else 1)


if __name__ == "__main__":
    main()
