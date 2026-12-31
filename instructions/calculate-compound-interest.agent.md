# Compound Interest Calculation Instructions

## When to use

- Use `tools/compound_interest.py` when asked to calculate compound interest and the principal, annual rate, compounding frequency, and term are known.
- The annual rate argument is a percentage, so pass `7.34` for 7.34%, not `0.0734`.
- For a term given in years and months, convert it to years as `years + months / 12`.
- The tool prints dollar amounts. Use it directly when the requested currency is USD; do not present its dollar output as another currency.

## How to invoke

Run from the project root, passing arguments in this order: principal, annual rate percentage, compounds per year, and total years.

```powershell
python tools\compound_interest.py <principal> <annual_rate_percent> <compounds_per_year> <total_years>
```

For example, to calculate $15,847 at 7.34%, compounded monthly, for 8 years and 7 months:

```powershell
python tools\compound_interest.py 15847 7.34 12 8.583333333333333333333333333
```

## How to present results

- Report both the final amount and interest earned, in that order.
- Use the two-decimal values printed by the tool; do not recalculate or round them further.
- Label each value clearly and retain the dollar sign for USD.

Example:

```text
Final amount: $29,697.95
Interest earned: $13,850.95
```
