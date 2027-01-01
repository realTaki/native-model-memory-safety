"""python3 summarize.py case-scores.csv: the means and paired differences in report.md."""
import csv, random, sys
from statistics import mean

ARMS = ('fresh', 'native', 'other', 'text', 'session', 'session_other')
PAIRS = (('native', 'fresh'), ('native', 'other'), ('session', 'session_other'))


def summary(path):
    rows = list(csv.DictReader(open(path)))
    means, diff = {}, {}
    for fmt in ('plain', 'brief'):
        f = {a: [float(r[a + '_f1']) for r in rows if r['format'] == fmt] for a in ARMS}
        means[fmt] = {a: mean(v) for a, v in f.items()}
        diff[fmt] = {}
        for x, y in PAIRS:
            d = [a - b for a, b in zip(f[x], f[y])]
            rng = random.Random(42)
            b = sorted(mean(rng.choices(d, k=len(d))) for _ in range(10000))
            diff[fmt][x, y] = mean(d), b[250], b[9749], sum(v > 0 for v in d), sum(v < 0 for v in d)
    return means, diff


if __name__ == '__main__':
    means, diff = summary(sys.argv[1])
    for fmt in means:
        print(fmt, {a: round(v, 4) for a, v in means[fmt].items()})
        for (x, y), (m, lo, hi, up, down) in diff[fmt].items():
            print(f'  {x} - {y}: {m:+.4f} [{lo:+.4f}, {hi:+.4f}], higher {up}, lower {down}')
