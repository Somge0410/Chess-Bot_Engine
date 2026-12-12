"""Turn raw Stockfish labels into a tuner file (step 2).

Reads the output of sf_label.py (FEN;result;cp;W;D;L, all from White's view)
and writes one line per position in the format the Texel tuner reads:

    <FEN> [0.700]

The label is Stockfish's expected score for White:

    label = (W + D / 2) / 1000

The game result stored in the raw file is ignored. Lines without a Stockfish
evaluation ("?") are skipped. Labels are written with three decimals, so a
certain win is "[1.000]" and a certain loss "[0.000]"; the tuner reads both.
Use 0 in the second column of sources.csv: the labels are from White's view.

Example:
  python -I sf_convert.py quiet-labeled.sf19-15k.raw quiet-labeled.sf19-15k.book
"""
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("raw", help="raw file written by sf_label.py")
    parser.add_argument("output", help="tuner file to write")
    args = parser.parse_args()

    written = 0
    skipped = 0
    label_sum = 0.0
    buckets = [0] * 10  # label distribution in steps of 0.1

    with open(args.raw, "r", encoding="utf-8") as raw, \
            open(args.output, "w", encoding="utf-8", newline="\n") as out:
        for line in raw:
            line = line.rstrip("\n")
            if not line:
                continue
            fields = line.split(";")
            if len(fields) != 6 or "?" in fields[3:]:
                skipped += 1
                continue
            fen = fields[0]
            w, d, l = (int(x) for x in fields[3:6])
            if w + d + l <= 0:
                skipped += 1
                continue
            label = (w + d / 2) / (w + d + l)
            out.write(f"{fen} [{label:.3f}]\n")
            written += 1
            label_sum += label
            buckets[min(int(label * 10), 9)] += 1

    print(f"written: {written}, skipped: {skipped}")
    if written:
        print(f"average label (White's expected score): {label_sum / written:.3f}")
        print("label distribution:")
        for i, count in enumerate(buckets):
            print(f"  {i / 10:.1f}-{(i + 1) / 10:.1f}: {count / written * 100:5.1f}%")
    return 0


if __name__ == "__main__":
    sys.exit(main())
