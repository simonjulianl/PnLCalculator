from enum import Enum

import typer
from typer import Argument, Option

from Utils.csv_parser import CSVParser


class AccountingMethod(str, Enum):
    FIFO = "fifo"
    LIFO = "lifo"


def main(
        input_file: str = Argument(help="Path to the CSV file containing trade data"),
        accounting_method: AccountingMethod = Option(
            "fifo",
            "--method",
            "-m",
            help="Accounting method: 'fifo' or 'lifo'"
        )
) -> None:
    """
    PnL Calculator - Calculate profit and loss from trading data using FIFO or LIFO accounting.

    Processes CSV files containing trade data and calculates PnL by matching buy and sell orders.
    """

    csv_parser = CSVParser()
    try:
        # Parse input file
        typer.echo(f"Parsing trades from: {input_file}", err=True)
        trades = csv_parser.parse_file(input_file)
        typer.echo(f"Loaded {len(trades)} trades", err=True)
    except typer.Exit:
        raise
    except Exception as e:
        typer.echo(f"Unexpected error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    typer.run(main)
