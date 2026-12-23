"""Reconcile a periodic debt payment ledger, principal/interest splits, capitalization and reported balances."""
import argparse
import json
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


def whole(value, name, low=1, high=1200):
    if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
        raise ValueError(f"{name} must be an integer from {low} to {high}")
    return value

def money(value, name):
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f"{name} must be numeric")
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        raise ValueError(f"{name} must be numeric") from None
    if not result.is_finite():
        raise ValueError(f"{name} must be finite")
    return result

def cents(value): return value.quantize(Decimal('0.01'),rounding=ROUND_HALF_UP)


def run(data):
    original=money(data['opening_principal'],'opening_principal')
    balance=cents(original)
    rate=money(data['annual_nominal_rate'],'annual_nominal_rate')
    frequency=whole(data.get('payments_per_year',12),'payments_per_year',1,366)
    tol=money(data.get('balance_tolerance','0.01'),'balance_tolerance')
    if original<0 or original!=balance or rate<0 or tol<0: raise ValueError('opening principal must be nonnegative in whole cents; rates and tolerance nonnegative')
    periodic=rate/frequency
    raw=data['payments']
    if not isinstance(raw,list) or not raw or len(raw)>1200: raise ValueError('provide 1–1200 payments')
    output=[]; total_interest=Decimal(0); total_principal=Decimal(0); total_capitalized=Decimal(0); total_unapplied=Decimal(0)
    for expected,p in enumerate(raw,1):
        period=whole(p['period'],'period')
        amount=money(p['amount'],'amount')
        if period!=expected or amount<0 or amount!=cents(amount): raise ValueError('payments must have consecutive periods and nonnegative cents amounts')
        opening=balance
        interest=cents(opening*periodic)
        interest_paid=min(amount,interest); unpaid_interest=interest-interest_paid
        principal_paid=min(opening,max(Decimal(0),amount-interest_paid))
        unapplied=amount-interest_paid-principal_paid
        balance=cents(opening-principal_paid+unpaid_interest)
        row=dict(period=period,opening_balance=str(opening),payment=str(amount),interest_due=str(interest),interest_paid=str(interest_paid),principal_paid=str(principal_paid),capitalized_unpaid_interest=str(unpaid_interest),unapplied_cash=str(unapplied),closing_balance=str(balance))
        total_interest+=interest_paid; total_principal+=principal_paid; total_capitalized+=unpaid_interest; total_unapplied+=unapplied
        if 'reported_closing_balance' in p:
            reported=money(p['reported_closing_balance'],'reported_closing_balance')
            if reported<0: raise ValueError('reported balance must be nonnegative')
            diff=reported-balance
            row.update(reported_balance=str(reported),reported_minus_calculated=str(diff),within_tolerance=abs(diff)<=tol)
        output.append(row)
    return {'schedule':output,'closing_balance':str(balance),'interest_paid':str(total_interest),'principal_paid':str(total_principal),'capitalized_interest':str(total_capitalized),'unapplied_cash':str(total_unapplied),'mismatch_periods':[p['period'] for p in output if p.get('within_tolerance') is False]}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', help='JSON file, or - for stdin')
    args = parser.parse_args(argv)
    try:
        raw = sys.stdin.read() if args.input == '-' else Path(args.input).read_text(encoding='utf-8')
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError('input must be a JSON object')
        print(json.dumps(run(data), indent=2, allow_nan=False))
    except (ValueError, TypeError, KeyError, ArithmeticError, OSError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
