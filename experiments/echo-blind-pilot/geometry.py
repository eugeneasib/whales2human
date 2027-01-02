"""Exploratory timing check for mussolene's #5660. No audio or random draws."""
from argparse import ArgumentParser
from collections import Counter
from math import cos, dist, hypot, radians, sin, sqrt

ORIGIN = (0, 0, 65)
ARRAY = (ORIGIN, (0.6, 0, 65), (0, 0.6, 65), (0, 0, 64.4))
GRID = [(i, j) for i in range(8) for j in range(8)]


def arrivals(i, j, receiver):
    """Return rounded reflection and delayed-source samples before common onset."""
    x, y = 10 + 0.12 * j, (i - 3.5) / 2
    angle = radians((0, 0.05, 0.2, 1)[i % 4])
    image = (x, y, 195)
    b = (0.4 * (x * cos(angle) - 130 * sin(angle)), 0.4 * y,
         65 + 0.4 * (x * sin(angle) + 130 * cos(angle)))
    radius = dist(image, ORIGIN)
    return (round(64 * dist(image, receiver)),
            round(64 * (0.6 * radius + dist(b, receiver))))


def transverse(i, j, d):
    """Compute both witness minus reference lags. Check against scalar ranges."""
    e0, b0 = arrivals(i, j, ORIGIN)
    e, b = arrivals(i, j, (0, d, 65))
    y = (i - 3.5) / 2
    length = hypot(10 + 0.12 * j, y, 130)
    echo = sqrt(length**2 + d**2 - 2 * d * y)
    other = 0.6 * length + sqrt(0.16 * length**2 + d**2 - 0.8 * d * y)
    if e0 != b0 or (e, b) != (round(64 * echo), round(64 * other)):
        raise ArithmeticError((i, j, d))
    return e - e0, b - b0


def bands(d):
    echoes, others = zip(*(transverse(i, j, d) for i, j in GRID))
    return (min(echoes), max(echoes)), (min(others), max(others))


def classify(lag, limits, error):
    """Require exactly one compatible band. Error applies to the full lag."""
    if error < 0:
        raise ValueError("negative error bound")
    (lo, hi), (left, right) = limits
    e = lo - error <= lag <= hi + error
    b = left - error <= lag <= right + error
    if e == b:
        return "ambiguous" if e else "outside"
    return "E" if e else "B"


def decide(lags, limits, error):
    """Conservative eight-pulse test. Missing values never get dropped."""
    if len(lags) != 8:
        raise ValueError("expected eight paired arrival lags")
    if any(t is None for t in lags):
        return "missing"
    calls = {classify(t, limits, error) for t in lags}
    if "outside" in calls:
        return "outside"
    if "ambiguous" in calls:
        return "ambiguous"
    return next(iter(calls)) if len(calls) == 1 else "inconsistent"


def diagnostic():
    peaks = [max(abs(e - b) for j in range(8) for r in ARRAY
                 for e, b in [arrivals(i, j, r)]) for i in range(8)]
    print("original max absolute gap per geometry", peaks)
    print("d (m) | E lag | B lag | paired gap:count | min B - max E")
    for d in (0, 0.6, 2, 5, 10):
        echo, other = bands(d)
        counts = Counter(b - e for i, j in GRID for e, b in [transverse(i, j, d)])
        print(d, echo, other, dict(sorted(counts.items())), other[0] - echo[1])
    limits = bands(10)
    gap = limits[1][0] - limits[0][1]
    safe = (gap - 1) // 2
    if safe < 0:
        raise ArithmeticError("overlapping 10 m bands")
    for i, j in GRID:
        for truth, t in zip(("E", "B"), transverse(i, j, 10)):
            for jitter in range(-safe, safe + 1):
                if classify(t + jitter, limits, safe) != truth:
                    raise ArithmeticError((i, j, truth, jitter))
    if classify(limits[0][1] + safe + 1, limits, safe + 1) != "ambiguous":
        raise ArithmeticError("expected overlap one sample beyond the bound")
    print("10 m guaranteed integer lag error radius (hidden grid point)", safe)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--lags", nargs=8, help="eight witness minus R0 lags, ? for missing")
    parser.add_argument("--distance", type=float, choices=(0.6, 2, 5, 10), default=10)
    parser.add_argument("--error", type=int, help="bound on absolute lag error in samples")
    args = parser.parse_args()
    if args.lags is None and args.error is None:
        diagnostic()
        return
    if args.lags is None or args.error is None or args.error < 0:
        parser.error("supply eight --lags and a nonnegative --error together")
    try:
        lags = [None if x == "?" else int(x) for x in args.lags]
    except ValueError:
        parser.error("lags must be integer samples or ?")
    print(decide(lags, bands(args.distance), args.error))


if __name__ == "__main__":
    main()
