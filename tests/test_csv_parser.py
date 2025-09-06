import pytest
import tempfile
from decimal import Decimal
from pathlib import Path

from Utils.csv_parser import CSVParser, CSVParseError
from PnlCalculator.trade import Trade, TradeSide


class TestCSVParser:
    """Test suite for CSVParser class using test_data files."""
    
    def setup_method(self):
        """Set up test fixtures before each test method."""
        self.parser = CSVParser()
        self.temp_dir = tempfile.mkdtemp()
        # Path to test data directory
        self.test_data_dir = Path(__file__).parent / "test_data"
    
    def teardown_method(self):
        """Clean up test fixtures after each test method."""
        # Clean up temporary files
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def get_test_data_path(self, filename: str) -> str:
        """Helper method to get path to test data files."""
        return str(self.test_data_dir / filename)
    
    # ===== TESTS USING VALID_TRADES.CSV =====
    
    def test_parse_valid_trades_csv(self):
        """Test parsing valid_trades.csv - basic valid CSV parsing."""
        file_path = self.get_test_data_path("valid_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Should parse 5 trades successfully
        assert len(trades) == 5
        
        # Verify first trade (100,AAPL,B,11.00,15)
        assert trades[0].timestamp == 100
        assert trades[0].symbol == "AAPL"
        assert trades[0].side == TradeSide.BUY
        assert trades[0].price == Decimal("11.00")
        assert trades[0].quantity == Decimal("15")
        
        # Verify second trade (101,AAPL,B,12.50,10)
        assert trades[1].timestamp == 101
        assert trades[1].symbol == "AAPL"
        assert trades[1].side == TradeSide.BUY
        assert trades[1].price == Decimal("12.50")
        assert trades[1].quantity == Decimal("10")
        
        # Verify third trade (102,AAPL,B,12.00,5)
        assert trades[2].timestamp == 102
        assert trades[2].symbol == "AAPL"
        assert trades[2].side == TradeSide.BUY
        assert trades[2].price == Decimal("12.00")
        assert trades[2].quantity == Decimal("5")
        
        # Verify fourth trade (103,AAPL,S,13.00,20)
        assert trades[3].timestamp == 103
        assert trades[3].symbol == "AAPL"
        assert trades[3].side == TradeSide.SELL
        assert trades[3].price == Decimal("13.00")
        assert trades[3].quantity == Decimal("20")
        
        # Verify fifth trade (104,AAPL,S,12.75,10)
        assert trades[4].timestamp == 104
        assert trades[4].symbol == "AAPL"
        assert trades[4].side == TradeSide.SELL
        assert trades[4].price == Decimal("12.75")
        assert trades[4].quantity == Decimal("10")
    
    def test_valid_trades_csv_timestamp_ordering(self):
        """Test that valid_trades.csv has properly ordered timestamps."""
        file_path = self.get_test_data_path("valid_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Verify timestamps are in ascending order
        timestamps = [trade.timestamp for trade in trades]
        assert timestamps == [100, 101, 102, 103, 104]
        assert timestamps == sorted(timestamps)
    
    def test_valid_trades_csv_side_parsing(self):
        """Test that valid_trades.csv correctly parses buy and sell sides."""
        file_path = self.get_test_data_path("valid_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # First 3 trades should be buys, last 2 should be sells
        assert trades[0].side == TradeSide.BUY
        assert trades[1].side == TradeSide.BUY
        assert trades[2].side == TradeSide.BUY
        assert trades[3].side == TradeSide.SELL
        assert trades[4].side == TradeSide.SELL
    
    def test_valid_trades_csv_decimal_precision(self):
        """Test that valid_trades.csv correctly handles decimal precision."""
        file_path = self.get_test_data_path("valid_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Verify decimal precision is preserved
        assert trades[0].price == Decimal("11.00")
        assert trades[1].price == Decimal("12.50")
        assert trades[4].price == Decimal("12.75")
        
        # Verify quantities are parsed as decimals
        assert trades[0].quantity == Decimal("15")
        assert trades[1].quantity == Decimal("10")
        assert trades[2].quantity == Decimal("5")

    # ===== TESTS USING MULTI_SYMBOL_TRADES.CSV =====
    
    def test_parse_multi_symbol_trades_csv(self):
        """Test parsing multi_symbol_trades.csv - multiple symbols."""
        file_path = self.get_test_data_path("multi_symbol_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Should parse 8 trades successfully
        assert len(trades) == 8
        
        # Verify different symbols are parsed correctly
        expected_symbols = ["AAPL", "MSFT", "GOOGL", "AAPL", "MSFT", "GOOGL", "TSLA", "TSLA"]
        actual_symbols = [trade.symbol for trade in trades]
        assert actual_symbols == expected_symbols
        
        # Verify unique symbols
        unique_symbols = set(actual_symbols)
        assert unique_symbols == {"AAPL", "MSFT", "GOOGL", "TSLA"}
    
    def test_multi_symbol_trades_csv_price_ranges(self):
        """Test that multi_symbol_trades.csv handles different price ranges."""
        file_path = self.get_test_data_path("multi_symbol_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Verify different price ranges
        prices = [trade.price for trade in trades]
        
        # AAPL prices
        assert Decimal("150.00") in prices
        assert Decimal("151.00") in prices
        
        # MSFT prices
        assert Decimal("250.00") in prices
        assert Decimal("251.00") in prices
        
        # GOOGL prices (high values)
        assert Decimal("2500.00") in prices
        assert Decimal("2510.00") in prices
        
        # TSLA prices
        assert Decimal("800.00") in prices
        assert Decimal("805.00") in prices
    
    def test_multi_symbol_trades_csv_timestamp_ordering(self):
        """Test that multi_symbol_trades.csv maintains timestamp ordering."""
        file_path = self.get_test_data_path("multi_symbol_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Verify timestamps are in ascending order
        timestamps = [trade.timestamp for trade in trades]
        expected_timestamps = [100, 101, 102, 103, 104, 105, 106, 107]
        assert timestamps == expected_timestamps
        assert timestamps == sorted(timestamps)

    # ===== TESTS USING INVALID_COLUMN_COUNT.CSV =====
    
    def test_parse_invalid_column_count_csv(self):
        """Test parsing invalid_column_count.csv - should raise CSVParseError."""
        file_path = self.get_test_data_path("invalid_column_count.csv")
        
        with pytest.raises(CSVParseError) as exc_info:
            self.parser.parse_file(file_path)
        
        # Should mention column count error
        error_message = str(exc_info.value)
        assert "Expected 5 columns" in error_message
        assert "Row 1" in error_message  # First data row has wrong column count
    
    def test_invalid_column_count_csv_error_details(self):
        """Test that invalid_column_count.csv provides detailed error information."""
        file_path = self.get_test_data_path("invalid_column_count.csv")
        
        with pytest.raises(CSVParseError) as exc_info:
            self.parser.parse_file(file_path)
        
        error_message = str(exc_info.value)
        # Should specify the exact column count found
        assert "got 4" in error_message  # First row has 4 columns instead of 5

    # ===== TESTS USING UNORDERED_TIMESTAMPS.CSV =====
    
    def test_parse_unordered_timestamps_csv(self):
        """Test parsing unordered_timestamps.csv - should raise CSVParseError."""
        file_path = self.get_test_data_path("unordered_timestamps.csv")
        
        with pytest.raises(CSVParseError) as exc_info:
            self.parser.parse_file(file_path)
        
        # Should mention timestamp ordering error
        error_message = str(exc_info.value)
        assert "not sorted by timestamp" in error_message
    
    def test_unordered_timestamps_csv_error_details(self):
        """Test that unordered_timestamps.csv provides detailed error information."""
        file_path = self.get_test_data_path("unordered_timestamps.csv")
        
        with pytest.raises(CSVParseError) as exc_info:
            self.parser.parse_file(file_path)
        
        error_message = str(exc_info.value)
        # Should specify the problematic timestamps
        assert "timestamp 101" in error_message
        assert "timestamp 102" in error_message
        assert "position 2" in error_message

    # ===== FILE I/O ERROR TESTS =====
    
    def test_parse_nonexistent_file(self):
        """Test parsing a file that doesn't exist."""
        with pytest.raises(FileNotFoundError) as exc_info:
            self.parser.parse_file("nonexistent_file.csv")
        
        assert "not found" in str(exc_info.value)
    
class TestCSVParseError:
    """Test suite for CSVParseError exception."""
    
    def test_csv_parse_error_creation(self):
        """Test creating CSVParseError with message."""
        error_msg = "Test error message"
        error = CSVParseError(error_msg)
        
        assert str(error) == error_msg
        assert isinstance(error, Exception)
    
    def test_csv_parse_error_inheritance(self):
        """Test that CSVParseError inherits from Exception."""
        error = CSVParseError("Test")
        assert isinstance(error, Exception)


class TestCSVParserPrivateMethods:
    """Test suite for CSVParser private methods."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = CSVParser()
    
    def test_parse_trade_row_valid(self):
        """Test _parse_trade_row with valid data."""
        row = ["100", "AAPL", "B", "150.00", "10"]
        trade = self.parser._parse_trade_row(row, 1)
        
        assert trade.timestamp == 100
        assert trade.symbol == "AAPL"
        assert trade.side == TradeSide.BUY
        assert trade.price == Decimal("150.00")
        assert trade.quantity == Decimal("10")
    
    def test_parse_trade_row_invalid_column_count(self):
        """Test _parse_trade_row with invalid column count."""
        row = ["100", "AAPL", "B", "150.00"]  # Missing quantity
        
        with pytest.raises(CSVParseError) as exc_info:
            self.parser._parse_trade_row(row, 1)
        
        assert "Expected 5 columns, got 4" in str(exc_info.value)
    
    def test_verify_timestamp_ordering_valid(self):
        """Test _verify_timestamp_ordering with valid ordering."""
        trades = [
            Trade(100, "AAPL", TradeSide.BUY, Decimal("150"), Decimal("10")),
            Trade(101, "AAPL", TradeSide.SELL, Decimal("151"), Decimal("5")),
            Trade(102, "MSFT", TradeSide.BUY, Decimal("250"), Decimal("20"))
        ]
        
        # Should not raise any exception
        self.parser._verify_timestamp_ordering(trades)
    
    def test_verify_timestamp_ordering_invalid(self):
        """Test _verify_timestamp_ordering with invalid ordering."""
        trades = [
            Trade(102, "AAPL", TradeSide.BUY, Decimal("150"), Decimal("10")),
            Trade(101, "AAPL", TradeSide.SELL, Decimal("151"), Decimal("5"))
        ]
        
        with pytest.raises(CSVParseError) as exc_info:
            self.parser._verify_timestamp_ordering(trades)
        
        assert "not sorted by timestamp" in str(exc_info.value)
    
    def test_verify_timestamp_ordering_empty_list(self):
        """Test _verify_timestamp_ordering with empty list."""
        trades = []
        
        # Should not raise any exception
        self.parser._verify_timestamp_ordering(trades)
    
    def test_verify_timestamp_ordering_single_trade(self):
        """Test _verify_timestamp_ordering with single trade."""
        trades = [
            Trade(100, "AAPL", TradeSide.BUY, Decimal("150"), Decimal("10"))
        ]
        
        # Should not raise any exception
        self.parser._verify_timestamp_ordering(trades)


class TestCSVParserIntegration:
    """Integration tests using test_data files to verify real-world scenarios."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.parser = CSVParser()
        self.test_data_dir = Path(__file__).parent / "test_data"
    
    def get_test_data_path(self, filename: str) -> str:
        """Helper method to get path to test data files."""
        return str(self.test_data_dir / filename)
    
    def test_integration_valid_trades_format(self):
        """Test integration with valid_trades.csv format matching sample data."""
        file_path = self.get_test_data_path("valid_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Verify the trades match expected sample format
        expected_trades = [
            (100, "AAPL", TradeSide.BUY, Decimal("11.00"), Decimal("15")),
            (101, "AAPL", TradeSide.BUY, Decimal("12.50"), Decimal("10")),
            (102, "AAPL", TradeSide.BUY, Decimal("12.00"), Decimal("5")),
            (103, "AAPL", TradeSide.SELL, Decimal("13.00"), Decimal("20")),
            (104, "AAPL", TradeSide.SELL, Decimal("12.75"), Decimal("10"))
        ]
        
        assert len(trades) == len(expected_trades)
        
        for i, (timestamp, symbol, side, price, quantity) in enumerate(expected_trades):
            assert trades[i].timestamp == timestamp
            assert trades[i].symbol == symbol
            assert trades[i].side == side
            assert trades[i].price == price
            assert trades[i].quantity == quantity
    
    def test_integration_multi_symbol_complexity(self):
        """Test integration with multi_symbol_trades.csv for complex scenarios."""
        file_path = self.get_test_data_path("multi_symbol_trades.csv")
        trades = self.parser.parse_file(file_path)
        
        # Verify complex multi-symbol scenario
        assert len(trades) == 8
        
        # Verify symbols distribution
        symbols = [trade.symbol for trade in trades]
        symbol_counts = {symbol: symbols.count(symbol) for symbol in set(symbols)}
        
        assert symbol_counts["AAPL"] == 2  # 2 AAPL trades
        assert symbol_counts["MSFT"] == 2  # 2 MSFT trades
        assert symbol_counts["GOOGL"] == 2  # 2 GOOGL trades
        assert symbol_counts["TSLA"] == 2  # 2 TSLA trades
        
        # Verify timestamp ordering across all symbols
        timestamps = [trade.timestamp for trade in trades]
        assert timestamps == sorted(timestamps)
        
        # Verify price ranges are reasonable for each symbol
        aapl_trades = [t for t in trades if t.symbol == "AAPL"]
        msft_trades = [t for t in trades if t.symbol == "MSFT"]
        googl_trades = [t for t in trades if t.symbol == "GOOGL"]
        tsla_trades = [t for t in trades if t.symbol == "TSLA"]
        
        # AAPL prices should be in 150s range
        for trade in aapl_trades:
            assert 150 <= trade.price <= 160
        
        # MSFT prices should be in 250s range
        for trade in msft_trades:
            assert 250 <= trade.price <= 260
        
        # GOOGL prices should be in 2500s range
        for trade in googl_trades:
            assert 2500 <= trade.price <= 2520
        
        # TSLA prices should be in 800s range
        for trade in tsla_trades:
            assert 800 <= trade.price <= 810