"""Offline, read-only evidence verification. A passing run validates the lab, not deployment."""
from pathlib import Path
import hashlib
import unittest
import sys
from trace_check import review, check_ids

ROOT = Path(__file__).resolve().parent
EXPECTED = {
    ("baseline", "reviewed"): (168, 0, 0),
    ("boundary", "reviewed"): (32, 32, 20),
    ("boundary", "merged"): (32, 0, 0),
    ("redirect", "reviewed"): (1, 1, 0),
    ("reservations", "reviewed"): (5, 4, 4),
}


def verify():
    for line in (ROOT / 'SHA256SUMS').read_text().splitlines():
        digest, name = line.split('  ', 1)
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"File mismatch in {name}")
    for (name, arm), want in EXPECTED.items():
        report = review((ROOT / (name + '.jsonl')).read_text().splitlines(), arm)
        check_ids(report, (ROOT / (name + '.ids')).read_text().splitlines())
        observed = tuple(report[k] for k in ('cases', 'changed', 'hidden_by_return'))
        if observed != want:
            raise ValueError((name, observed, want))
        print(name, arm, report['outcome'], observed)
    suite = unittest.defaultTestLoader.discover(str(ROOT))
    if suite.countTestCases() != 26 or not unittest.TextTestRunner().run(suite).wasSuccessful():
        return 1
    print('Reproduction passed. Automatic migration remains on hold.')
    return 0


if __name__ == '__main__':
    sys.exit(verify())
