"""Label positions with Stockfish's WDL estimate (step 1: raw data).

Every input position is searched with a fixed node count. One output line is
written per input position, in input order:

    FEN;result;cp;W;D;L

  FEN     full FEN (move counters "0 1" are added when the input has none)
  result  game result from the input file, White's view (1.0 / 0.5 / 0.0),
          or "-" when the line has none. Kept for reference only.
  cp      Stockfish score from White's view; mate scores as "#N" / "#-N"
  W;D;L   Stockfish win/draw/loss in per mille, from White's view

Stockfish reports score and WDL from the side to move's point of view; this
script flips both for positions with Black to move. Positions Stockfish could
not evaluate are written with "?" in the Stockfish fields and are skipped by
sf_convert.py.

The run can be stopped and restarted: lines already in the output file are
kept and the matching input positions are skipped.

Input formats: EPD with c9 "1-0"; (quiet-labeled), FEN [1.0] (lichess book),
or plain FEN lines.

Example:
  python -I sf_label.py --engine stockfish.exe --input quiet-labeled.epd ^
      --output quiet-labeled.sf19-15k.raw --nodes 15000 --workers 10
"""
import argparse
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from queue import Queue

CHUNK = 2000


def parse_input_line(line):
    """Return (fen, side_to_move, result) or None for lines without a position."""
    parts = line.split()
    if len(parts) < 4 or "/" not in parts[0]:
        return None
    fen_fields = parts[:4]
    if len(parts) >= 6 and parts[4].isdigit() and parts[5].isdigit():
        fen_fields += parts[4:6]
    else:
        fen_fields += ["0", "1"]
    fen = " ".join(fen_fields)

    if '"1-0"' in line or "[1.0]" in line:
        result = "1.0"
    elif '"1/2-1/2"' in line or "[0.5]" in line:
        result = "0.5"
    elif '"0-1"' in line or "[0.0]" in line:
        result = "0.0"
    else:
        result = "-"
    return fen, parts[1], result


class Engine:
    def __init__(self, exe, hash_mb):
        self.exe = exe
        self.hash_mb = hash_mb
        self.start()

    def start(self):
        self.proc = subprocess.Popen(
            [self.exe], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, bufsize=1)
        self.send("uci")
        self.read_until("uciok")
        self.send("setoption name Threads value 1")
        self.send(f"setoption name Hash value {self.hash_mb}")
        self.send("setoption name UCI_ShowWDL value true")
        self.send("isready")
        self.read_until("readyok")

    def restart(self):
        try:
            self.proc.kill()
        except Exception:
            pass
        self.start()

    def send(self, command):
        self.proc.stdin.write(command + "\n")
        self.proc.stdin.flush()

    def read_until(self, token):
        lines = []
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("Stockfish exited unexpectedly")
            lines.append(line)
            if line.startswith(token):
                return lines

    def search(self, fen, nodes):
        """Return (score, wdl) from the side to move's view.

        score is ("cp", n) or ("mate", n); wdl is (W, D, L) in per mille.
        """
        self.send("ucinewgame")
        self.send(f"position fen {fen}")
        self.send(f"go nodes {nodes}")
        score = None
        wdl = None
        for line in self.read_until("bestmove"):
            if not line.startswith("info") or " score " not in line:
                continue
            if " lowerbound" in line or " upperbound" in line:
                continue
            tokens = line.split()
            i = tokens.index("score")
            score = (tokens[i + 1], int(tokens[i + 2]))
            if "wdl" in tokens:
                j = tokens.index("wdl")
                wdl = (int(tokens[j + 1]), int(tokens[j + 2]), int(tokens[j + 3]))
            else:
                wdl = None
        if score is not None and wdl is None:
            # Positions without legal moves are reported without a search.
            if score == ("mate", 0):
                wdl = (0, 0, 1000)
            elif score == ("cp", 0):
                wdl = (0, 1000, 0)
        return score, wdl


def to_white_view(side_to_move, score, wdl):
    kind, value = score
    w, d, l = wdl
    if side_to_move == "b":
        value = -value
        w, l = l, w
    if kind == "mate":
        cp = f"#{value}"
    else:
        cp = str(value)
    return cp, w, d, l


def count_positions(path):
    count = 0
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            if parse_input_line(line) is not None:
                count += 1
    return count


def prepare_output(path):
    """Drop a partially written last line and return the number of complete lines."""
    if not os.path.exists(path):
        return 0
    with open(path, "rb") as f:
        data = f.read()
    if data and not data.endswith(b"\n"):
        data = data[: data.rfind(b"\n") + 1]
        with open(path, "wb") as f:
            f.write(data)
    return data.count(b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--engine", required=True, help="path to the Stockfish executable")
    parser.add_argument("--input", required=True, help="positions to label")
    parser.add_argument("--output", required=True, help="raw output file (appended to)")
    parser.add_argument("--nodes", type=int, default=15000, help="nodes per position")
    parser.add_argument("--workers", type=int, default=10,
                        help="parallel Stockfish processes, one thread each")
    parser.add_argument("--hash", type=int, default=16, help="hash per process in MB")
    parser.add_argument("--limit", type=int, default=0,
                        help="label only the first N positions (0 = all)")
    args = parser.parse_args()

    total = count_positions(args.input)
    if args.limit > 0:
        total = min(total, args.limit)
    done = prepare_output(args.output)
    print(f"{total} positions, {done} already labeled, {args.workers} workers, "
          f"{args.nodes} nodes each", flush=True)
    if done >= total:
        print("Nothing to do.", flush=True)
        return

    engines = Queue()
    for _ in range(args.workers):
        engines.put(Engine(args.engine, args.hash))

    def label(item):
        fen, side_to_move, result = item
        engine = engines.get()
        try:
            for attempt in range(2):
                try:
                    score, wdl = engine.search(fen, args.nodes)
                    break
                except Exception:
                    engine.restart()
                    score, wdl = None, None
        finally:
            engines.put(engine)
        if score is None or wdl is None:
            return f"{fen};{result};?;?;?;?"
        cp, w, d, l = to_white_view(side_to_move, score, wdl)
        return f"{fen};{result};{cp};{w};{d};{l}"

    start = time.time()
    block_start = start
    labeled_this_run = 0
    index = 0
    chunk = []

    with open(args.input, "r", encoding="utf-8", errors="replace") as source, \
            open(args.output, "a", encoding="utf-8", newline="\n") as out, \
            ThreadPoolExecutor(max_workers=args.workers) as pool:

        def flush_chunk():
            nonlocal labeled_this_run
            size = len(chunk)
            for line in pool.map(label, chunk):
                out.write(line + "\n")
            out.flush()
            labeled_this_run += size
            chunk.clear()
            # Speed of this block only, so that a pause (sleep, closed lid)
            # affects one progress line instead of the rest of the run.
            elapsed = time.time() - block_start
            rate = size / elapsed if elapsed > 0 else 0.0
            remaining = total - done - labeled_this_run
            eta = remaining / rate if rate > 0 else 0.0
            print(f"{done + labeled_this_run}/{total} "
                  f"({(done + labeled_this_run) / total * 100:5.1f}%)  "
                  f"{rate:7.1f} pos/s  ETA {eta / 3600:5.2f} h", flush=True)

        for line in source:
            item = parse_input_line(line)
            if item is None:
                continue
            index += 1
            if index > total:
                break
            if index <= done:
                continue
            if not chunk:
                block_start = time.time()
            chunk.append(item)
            if len(chunk) >= CHUNK:
                flush_chunk()
        if chunk:
            flush_chunk()

    while not engines.empty():
        engine = engines.get()
        try:
            engine.send("quit")
        except Exception:
            pass
    print(f"Finished in {(time.time() - start) / 3600:.2f} h.", flush=True)


if __name__ == "__main__":
    sys.exit(main())
