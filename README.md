# Amortization ledger reconciliation

A loan servicer reports a closing balance of 801 when a payment ledger appears to imply 800. Rather than trusting the final figure, reconcile the actual payment against accrued interest, principal and any capitalization, reporting discrepancies per period.

## Try it

Python 3.10+; standard library only. From the repository root:

```sh
python amortization_reconcile.py example.json
```

`example.json` starts with principal 1,000.00, a nominal annual rate of 12% and monthly payments. The first 110.00 payment leaves 900.00; the second 109.00 pays 9.00 interest and 100.00 principal, leaving 800.00. The input reports 801.00 for period 2, so the audit returns:

```json
{
  "closing_balance": "800.00",
  "interest_paid": "19.00",
  "principal_paid": "200.00",
  "mismatch_periods": [2]
}
```

This is a selected field extract; the full output includes each period and the 1.00 discrepancy.

## Conventions and limits

Interest = opening principal × annual nominal decimal rate ÷ payments per year, rounded half-up to cents. Payments go toward interest then principal; unpaid interest capitalizes and cash after full repayment is unapplied. Consecutive periods and cents-based amounts are required. The tolerance compares reported to calculated closing balance. No fees, variable rates, daily accrual, penalties or legal loan-contract rules are modeled.

## Develop

The script accepts a JSON filename or `-` for stdin and writes JSON to stdout. Its `run(data)` function accepts a loaded JSON object. Invalid CLI input exits with code 2.

```sh
python -m unittest discover -v
```

MIT license.
