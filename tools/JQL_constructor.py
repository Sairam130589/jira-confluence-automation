import argparse


def build_jql(conditions: list[str]) -> str:
    clauses = [condition.strip() for condition in conditions]
    if not clauses or any(not clause for clause in clauses):
        raise ValueError("provide one or more non-empty JQL conditions")
    return " AND ".join(f"({clause})" for clause in clauses)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Combine JQL conditions with AND."
    )
    parser.add_argument(
        "conditions",
        nargs="+",
        help="JQL conditions to combine; quote conditions containing spaces",
    )
    args = parser.parse_args(argv)

    try:
        print(build_jql(args.conditions))
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
