"""
CSV Parser for PnL Calculator

This module provides a class-based CSV parser for parsing trade data from CSV files
and converting them into a list of Trade objects with comprehensive validation.
"""

import csv
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import List

from Utils.trade import Trade, TradeSide


class CSVParseError(Exception):
    """Custom exception for CSV parsing errors."""
    pass


class CSVParser:
    """
    CSV Parser class for parsing trade data from CSV files.
    
    This class provides configurable CSV parsing with comprehensive validation
    and error handling for trade data.
    """

    def parse_file(self, filename: str) -> List[Trade]:
        """
        Parse a CSV file and return a list of Trade objects.
        
        Args:
            filename: Path to the CSV file containing trade data
            
        Returns:
            List of Trade objects sorted by timestamp
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            CSVParseError: If the CSV format is invalid or contains invalid data
        """
        trades = []
        file_path = Path(filename)

        if not file_path.exists():
            raise FileNotFoundError(f"Input file '{filename}' not found")

        try:
            with open(file_path, 'r', newline='', encoding='utf-8') as csvfile:
                reader = csv.reader(csvfile, delimiter=',')

                # Skip header row (first line is always assumed to be header)
                header_row = next(reader, None)
                if header_row is None:
                    raise CSVParseError(f"Input file '{filename}' is empty")

                # Start processing data rows
                row_num = 1

                # Process remaining rows
                for row in reader:
                    trade = self._parse_trade_row(row, row_num)
                    trades.append(trade)
                    row_num += 1

        except (IOError, OSError) as e:
            raise CSVParseError(f"Error reading file '{filename}': {e}")
        except CSVParseError:
            raise
        except Exception as e:
            raise CSVParseError(f"Unexpected error parsing file '{filename}': {e}")

        # Verify trades are sorted by timestamp as a guard clause
        self._verify_timestamp_ordering(trades)

        return trades

    def _parse_trade_row(self, row: List[str], row_num: int) -> Trade:
        """
        Parse a single CSV row into a Trade object.
        
        Args:
            row: List of CSV values [timestamp, symbol, side, price, quantity]
            row_num: Row number for error reporting
            
        Returns:
            Trade object
            
        Raises:
            CSVParseError: If the row format is invalid
        """
        if len(row) != 5:
            raise CSVParseError(f"Row {row_num}: Expected 5 columns, got {len(row)}")

        try:
            # Parse and validate timestamp
            timestamp_str = row[0].strip()
            if not timestamp_str:
                raise CSVParseError(f"Row {row_num}: Timestamp cannot be empty")
            timestamp = int(timestamp_str)

            # Parse and validate symbol
            symbol = row[1].strip()
            if not symbol:
                raise CSVParseError(f"Row {row_num}: Symbol cannot be empty")

            # Parse and validate side
            side_str = row[2].strip().upper()
            if side_str not in ['B', 'S']:
                raise CSVParseError(f"Row {row_num}: Side must be 'B' or 'S', got '{side_str}'")
            side = TradeSide(side_str)

            # Parse and validate price
            price_str = row[3].strip()
            if not price_str:
                raise CSVParseError(f"Row {row_num}: Price cannot be empty")
            try:
                price = Decimal(price_str)
            except InvalidOperation:
                raise CSVParseError(f"Row {row_num}: Invalid price format '{price_str}'")

            if price <= 0:
                raise CSVParseError(f"Row {row_num}: Price must be positive, got {price}")

            # Parse and validate quantity
            quantity_str = row[4].strip()
            if not quantity_str:
                raise CSVParseError(f"Row {row_num}: Quantity cannot be empty")
            try:
                quantity = Decimal(quantity_str)
            except InvalidOperation:
                raise CSVParseError(f"Row {row_num}: Invalid quantity format '{quantity_str}'")

            if quantity <= 0:
                raise CSVParseError(f"Row {row_num}: Quantity must be positive, got {quantity}")

            return Trade(
                timestamp=timestamp,
                symbol=symbol,
                side=side,
                price=price,
                quantity=quantity
            )

        except CSVParseError:
            raise
        except (ValueError, IndexError) as e:
            raise CSVParseError(f"Row {row_num}: Invalid data format - {e}")

    def _verify_timestamp_ordering(self, trades: List[Trade]) -> None:
        """
        Verify that trades are sorted by timestamp in non-decreasing order.
        
        Args:
            trades: List of Trade objects to verify
            
        Raises:
            CSVParseError: If trades are not properly sorted
        """
        for i in range(1, len(trades)):
            if trades[i].timestamp < trades[i - 1].timestamp:
                raise CSVParseError(
                    f"Trades are not sorted by timestamp: "
                    f"timestamp {trades[i].timestamp} at position {i + 1} "
                    f"comes before timestamp {trades[i - 1].timestamp} at position {i}"
                )
