import argparse
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext


def decimal_argument(value: str) -> Decimal:
    try:
        number = Decimal(value)
    except InvalidOperation as error:
        raise argparse.ArgumentTypeError("must be a number") from error
    if not number.is_finite():
        raise argparse.ArgumentTypeError("must be a finite number")
    return number


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Calculate compound interest for a given principal and term."
    )
    parser.add_argument("principal", type=decimal_argument, help="initial amount")
    parser.add_argument(
        "annual_rate",
        type=decimal_argument,
        help="annual interest rate as a percentage (for example, 7.34)",
    )
    parser.add_argument(
        "compounds_per_year", type=int, help="number of compounding periods per year"
    )
    parser.add_argument(
        "total_years", type=decimal_argument, help="investment term in years"
    )
    args = parser.parse_args()

    if args.principal < 0:
        parser.error("principal must be non-negative")
    if args.annual_rate < 0:
        parser.error("annual_rate must be non-negative")
    if args.compounds_per_year <= 0:
        parser.error("compounds_per_year must be a positive integer")
    if args.total_years < 0:
        parser.error("total_years must be non-negative")

    principal = args.principal.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    periodic_rate = args.annual_rate / Decimal("100") / args.compounds_per_year
    periods = Decimal(args.compounds_per_year) * args.total_years

    with localcontext() as context:
        amount = principal * context.power(Decimal("1") + periodic_rate, periods)
    amount = amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    interest = amount - principal

    print(f"Final amount: ${amount:,.2f}")
    print(f"Interest earned: ${interest:,.2f}")


if __name__ == "__main__":
    main()
