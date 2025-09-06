import sys

import typer
from loguru import logger
from typer import Argument, Option

from PnlCalculator.pnl_calculator import AccountingMethod, PnLCalculator
from Utils.csv_parser import CSVParser


def main(
        input_file: str = Argument(help="Path to the CSV file containing trade data"),
        accounting_method: AccountingMethod = Option(
            "fifo",
            "--method",
            "-m",
            help="Accounting method: 'fifo' or 'lifo'"
        ),
        verbose: bool = Option(
            False,
            "--verbose",
            "-v",
            help="Enable verbose (debug) logging"
        )
) -> None:
    """
    PnL Calculator - Calculate profit and loss from trading data using FIFO or LIFO accounting.

    Processes CSV files containing trade data and calculates PnL by matching buy and sell orders.
    """

    configure_logger(verbose)

    csv_parser = CSVParser()
    pnl_calculator = PnLCalculator(accounting_method)

    try:
        # Parse input file
        logger.debug(f"Parsing trades from: {input_file}")
        trades = csv_parser.parse_file(input_file)
        logger.debug(f"Loaded {len(trades)} trades")

        # Calculate PnL
        logger.debug(f"Calculating PnL using {accounting_method.value} method")
        pnl_calculator.process_trades(trades)
    except typer.Exit:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {e}", err=True)
        raise typer.Exit(1)


def configure_logger(verbose: bool):
    config = {
        "handlers": [
            {"sink": sys.stdout, "level": "DEBUG" if verbose else "INFO"},
        ],
    }
    logger.configure(**config)


if __name__ == "__main__":
    typer.run(main)
