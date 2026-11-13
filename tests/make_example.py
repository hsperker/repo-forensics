"""Create a NEW synthetic Git repo for the example; never run against a real repo."""
import argparse
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from test_assessment import Repo


def module(kind, usd, extra=''):
    name = 'invoice_total' if kind == 'invoice' else 'quote_total'
    return (f'def {name}(amount, currency):\n'
            f'    rates = {{"EUR": 1.0, "USD": {usd}}}\n'
            '    if currency == "EUR":\n'
            '        return round(amount * rates["EUR"], 2)\n'
            '    if currency == "USD":\n'
            '        return round(amount * rates["USD"], 2)\n'
            '    raise ValueError("unsupported currency")\n' + extra)


def tests(usd, negative=False):
    result = ('from src.invoice import invoice_total\n'
              'from src.quote import quote_total\n\n'
              'def test_totals():\n'
              f'    assert invoice_total(10, "USD") == {10*usd:.1f}\n'
              f'    assert quote_total(10, "USD") == {10*usd:.1f}\n')
    if negative:
        result += '\ndef test_zero():\n    assert invoice_total(0, "EUR") == 0\n'
    return result


def build(path):
    repo = Repo(path)  # mkdir fails if path exists; there is no destructive overwrite.
    repo.commit({'src/invoice.py':module('invoice',1.1),'src/quote.py':module('quote',1.1),
                 'tests/test_totals.py':tests(1.1),'README.md':'Synthetic currency example.\n',
                 'vendor/bundle.js':'generated 1\n'})
    for rate in (1.2,1.3):
        repo.commit({'src/invoice.py':module('invoice',rate),
                     'src/quote.py':module('quote',rate),'tests/test_totals.py':tests(rate)},
                    author='two@example.invalid')
    repo.commit({'README.md':'Synthetic currency example; rates are fixture values.\n'})
    repo.commit({'src/invoice.py':module('invoice',1.4),
                 'src/quote.py':module('quote',1.4),'tests/test_totals.py':tests(1.4)})
    repo.commit({'src/quote.py':module('quote',1.4,'\ndef quote_label():\n    return "estimate"\n')})
    invoice = module('invoice',1.4).replace('    rates =',
        '    if amount < 0:\n        raise ValueError("negative amount")\n    rates =')
    repo.commit({'src/invoice.py':invoice,'tests/test_totals.py':tests(1.4,True)})
    repo.commit({f'vendor/generated-{n}.js':'generated update\n' for n in range(5)},
                author='robot@example.invalid')
    return repo.git('rev-parse','HEAD').decode().strip()


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo',required=True,help='nonexistent destination; parent must exist')
    args=parser.parse_args()
    print(build(Path(args.repo)))
