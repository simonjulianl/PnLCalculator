from decimal import Decimal
from unittest.mock import patch

import pytest
import typer

from PnlCalculator.pnl_calculator import PnLCalculator, AccountingMethod
from PnlCalculator.trade import Trade, TradeSide


class TestPnLCalculator:
    """Test suite for PnLCalculator class."""

    def setup_method(self):
        """Set up test fixtures before each test method."""
        from loguru import logger
        logger.disable("PnlCalculator")  # turn off logging during testing

        self.fifo_calculator = PnLCalculator(AccountingMethod.FIFO)
        self.lifo_calculator = PnLCalculator(AccountingMethod.LIFO)

    # ===== TEST CASE 1: NORMAL SINGLE SYMBOL SCENARIOS =====

    def test_single_symbol_fifo_basic(self):
        """Test basic FIFO calculation with single symbol (matches sample data)."""
        trades = [
            Trade(100, "AAPL", TradeSide.BUY, Decimal("11.00"), Decimal("15")),
            Trade(101, "AAPL", TradeSide.BUY, Decimal("12.50"), Decimal("10")),
            Trade(102, "AAPL", TradeSide.BUY, Decimal("12.00"), Decimal("5")),
            Trade(103, "AAPL", TradeSide.SELL, Decimal("13.00"), Decimal("20")),
            Trade(104, "AAPL", TradeSide.SELL, Decimal("12.75"), Decimal("10"))
        ]

        with patch('typer.echo'):  # Mock stdout output
            results = self.fifo_calculator.process_trades(trades)

        # Should have 2 PnL results (2 sell trades)
        assert len(results) == 2

        # First sell (timestamp 103): 15×(13.00-11.00) + 5×(13.00-12.50) = 30.00 + 2.50 = 32.50
        assert results[0].timestamp == 103
        assert results[0].symbol == "AAPL"
        assert results[0].pnl == Decimal("32.50")

        # Second sell (timestamp 104): 5×(12.75-12.50) + 5*(12.75-12.00) = 5.0
        assert results[1].timestamp == 104
        assert results[1].symbol == "AAPL"
        assert results[1].pnl == Decimal("5.00")

    def test_single_symbol_lifo_basic(self):
        """Test basic LIFO calculation with single symbol."""
        trades = [
            Trade(100, "AAPL", TradeSide.BUY, Decimal("11.00"), Decimal("15")),
            Trade(101, "AAPL", TradeSide.BUY, Decimal("12.50"), Decimal("10")),
            Trade(102, "AAPL", TradeSide.BUY, Decimal("12.00"), Decimal("5")),
            Trade(103, "AAPL", TradeSide.SELL, Decimal("13.00"), Decimal("20")),
            Trade(104, "AAPL", TradeSide.SELL, Decimal("12.75"), Decimal("10"))
        ]

        with patch('typer.echo'):  # Mock stdout output
            results = self.lifo_calculator.process_trades(trades)

        # Should have 2 PnL results (2 sell trades)
        assert len(results) == 2

        # First sell (timestamp 103): 5×(13.00-12.00) + 10×(13.00-12.50) + 5×(13.00-11.00) = 5.00 + 5.00 + 10.00 = 20.00
        assert results[0].timestamp == 103
        assert results[0].symbol == "AAPL"
        assert results[0].pnl == Decimal("20.00")

        # Second sell (timestamp 104): 10×(12.75-11.00) = 17.50
        assert results[1].timestamp == 104
        assert results[1].symbol == "AAPL"
        assert results[1].pnl == Decimal("17.50")

    def test_single_symbol_partial_fills(self):
        """Test FIFO with partial fills and position tracking."""
        trades = [
            Trade(100, "MSFT", TradeSide.BUY, Decimal("100.00"), Decimal("50")),
            Trade(101, "MSFT", TradeSide.SELL, Decimal("105.00"), Decimal("30")),  # Partial sell
            Trade(102, "MSFT", TradeSide.BUY, Decimal("102.00"), Decimal("25")),
            Trade(103, "MSFT", TradeSide.SELL, Decimal("108.00"), Decimal("45"))  # Sell remaining + new
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        assert len(results) == 2

        # First sell: 30×(105.00-100.00) = 150.00
        assert results[0].pnl == Decimal("150.00")

        # Second sell: 20×(108.00-100.00) + 25×(108.00-102.00) = 160.00 + 150.00 = 310.00
        assert results[1].pnl == Decimal("310.00")

    # ===== TEST CASE 2: MULTIPLE SYMBOLS SCENARIOS =====

    def test_multiple_symbols_fifo(self):
        """Test FIFO calculation with multiple symbols."""
        trades = [
            # AAPL trades
            Trade(100, "AAPL", TradeSide.BUY, Decimal("150.00"), Decimal("10")),
            Trade(101, "AAPL", TradeSide.BUY, Decimal("151.00"), Decimal("5")),
            # MSFT trades
            Trade(102, "MSFT", TradeSide.BUY, Decimal("250.00"), Decimal("20")),
            Trade(103, "MSFT", TradeSide.BUY, Decimal("252.00"), Decimal("15")),
            # GOOGL trades
            Trade(104, "GOOGL", TradeSide.BUY, Decimal("2500.00"), Decimal("2")),
            # Sell trades
            Trade(105, "AAPL", TradeSide.SELL, Decimal("155.00"), Decimal("12")),  # 10×5 + 2×4 = 58
            Trade(106, "MSFT", TradeSide.SELL, Decimal("260.00"), Decimal("25")),  # 20×10 + 5×8 = 240
            Trade(107, "GOOGL", TradeSide.SELL, Decimal("2600.00"), Decimal("1"))  # 1×100 = 100
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        assert len(results) == 3

        # AAPL: 10×(155.00-150.00) + 2×(155.00-151.00) = 50.00 + 8.00 = 58.00
        assert results[0].symbol == "AAPL"
        assert results[0].pnl == Decimal("58.00")

        # MSFT: 20×(260.00-250.00) + 5×(260.00-252.00) = 200.00 + 40.00 = 240.00
        assert results[1].symbol == "MSFT"
        assert results[1].pnl == Decimal("240.00")

        # GOOGL: 1×(2600.00-2500.00) = 100.00
        assert results[2].symbol == "GOOGL"
        assert results[2].pnl == Decimal("100.00")

    def test_multiple_symbols_lifo(self):
        """Test LIFO calculation with multiple symbols."""
        trades = [
            # AAPL trades
            Trade(100, "AAPL", TradeSide.BUY, Decimal("150.00"), Decimal("10")),
            Trade(101, "AAPL", TradeSide.BUY, Decimal("151.00"), Decimal("5")),
            # MSFT trades
            Trade(102, "MSFT", TradeSide.BUY, Decimal("250.00"), Decimal("20")),
            Trade(103, "MSFT", TradeSide.BUY, Decimal("252.00"), Decimal("15")),
            # Sell trades
            Trade(104, "AAPL", TradeSide.SELL, Decimal("155.00"), Decimal("12")),  # LIFO: 5×4 + 7×5 = 55
            Trade(105, "MSFT", TradeSide.SELL, Decimal("260.00"), Decimal("25"))  # LIFO: 15×8 + 10×10 = 220
        ]

        with patch('typer.echo'):
            results = self.lifo_calculator.process_trades(trades)

        assert len(results) == 2
        # AAPL LIFO: 5×(155.00-151.00) + 7×(155.00-150.00) = 20.00 + 35.00 = 55.00
        assert results[0].symbol == "AAPL"
        assert results[0].pnl == Decimal("55.00")

        # MSFT LIFO: 15×(260.00-252.00) + 10×(260.00-250.00) = 120.00 + 100.00 = 220.00
        assert results[1].symbol == "MSFT"
        assert results[1].pnl == Decimal("220.00")

    def test_multiple_symbols_interleaved_trades(self):
        """Test multiple symbols with interleaved buy/sell trades."""
        trades = [
            Trade(100, "AAPL", TradeSide.BUY, Decimal("100.00"), Decimal("10")),
            Trade(101, "MSFT", TradeSide.BUY, Decimal("200.00"), Decimal("5")),
            Trade(102, "AAPL", TradeSide.SELL, Decimal("110.00"), Decimal("5")),  # PnL: 50.00
            Trade(103, "MSFT", TradeSide.SELL, Decimal("220.00"), Decimal("3")),  # PnL: 60.00
            Trade(104, "AAPL", TradeSide.BUY, Decimal("105.00"), Decimal("8")),
            Trade(105, "AAPL", TradeSide.SELL, Decimal("115.00"), Decimal("10")),  # PnL: 5×15 + 5×10 = 125.00
            Trade(106, "MSFT", TradeSide.SELL, Decimal("210.00"), Decimal("2"))  # PnL: 20.00
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        assert len(results) == 4

        # Verify PnL calculations
        assert results[0].symbol == "AAPL" and results[0].pnl == Decimal("50.00")
        assert results[1].symbol == "MSFT" and results[1].pnl == Decimal("60.00")
        assert results[2].symbol == "AAPL" and results[2].pnl == Decimal("125.00")
        assert results[3].symbol == "MSFT" and results[3].pnl == Decimal("20.00")

    # ===== TEST CASE 3: DECIMAL PRECISION EDGE CASES =====

    def test_decimal_precision_rounding_round_up(self):
        """Test specific ROUND_HALF_DOWN behavior."""
        trades = [
            Trade(100, "TEST", TradeSide.BUY, Decimal("10.333"), Decimal("3")),
            Trade(101, "TEST", TradeSide.SELL, Decimal("10.666"), Decimal("3"))
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        # PnL = 3 × (10.666 - 10.333) = 3 × 0.333 = 0.999 => 1.00
        assert results[0].pnl == Decimal("1.00")

    def test_decimal_precision_rounding_round_down(self):
        """Test specific ROUND_HALF_DOWN behavior."""
        trades = [
            Trade(100, "TEST", TradeSide.BUY, Decimal("10.333"), Decimal("1")),
            Trade(101, "TEST", TradeSide.SELL, Decimal("10.666"), Decimal("1"))
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        # PnL = 1 × (10.666 - 10.333) = 0.333 => 0.33
        assert results[0].pnl == Decimal("0.33")

    def test_decimal_precision_half_down_rounding(self):
        """Test specific ROUND_HALF_DOWN behavior."""
        trades = [
            Trade(100, "TEST", TradeSide.BUY, Decimal("10.00"), Decimal("2")),
            Trade(101, "TEST", TradeSide.SELL, Decimal("10.125"), Decimal("2"))
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        # PnL = 2 × (10.125 - 10.00) = 2 × 0.125 = 0.25
        # Should remain 0.25 (no rounding needed)
        assert results[0].pnl == Decimal("0.25")

    def test_decimal_precision_complex_calculation(self):
        """Test complex decimal calculations with multiple positions."""
        trades = [
            Trade(100, "PREC", TradeSide.BUY, Decimal("33.333"), Decimal("3")),
            Trade(101, "PREC", TradeSide.BUY, Decimal("66.667"), Decimal("6")),
            Trade(102, "PREC", TradeSide.SELL, Decimal("50.000"), Decimal("9"))
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        # FIFO: 3×(50.000-33.333) + 6×(50.000-66.667) = 3×16.667 + 6×(-16.667) = 50.001 - 100.002 = -50.001
        # With ROUND_HALF_DOWN, should round to -50.00
        assert results[0].pnl == Decimal("-50.00")

    def test_decimal_precision_fractional_shares(self):
        """Test calculations with fractional share quantities."""
        trades = [
            Trade(100, "FRAC", TradeSide.BUY, Decimal("100.00"), Decimal("2.5")),
            Trade(101, "FRAC", TradeSide.BUY, Decimal("110.00"), Decimal("1.75")),
            Trade(102, "FRAC", TradeSide.SELL, Decimal("120.00"), Decimal("3.25"))
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        # FIFO: 2.5×(120.00-100.00) + 0.75×(120.00-110.00) = 2.5×20 + 0.75×10 = 50.00 + 7.50 = 57.50
        assert results[0].pnl == Decimal("57.50")

    def test_decimal_precision_very_small_amounts(self):
        """Test calculations with very small decimal amounts."""
        trades = [
            Trade(100, "TINY", TradeSide.BUY, Decimal("0.001"), Decimal("1000")),
            Trade(101, "TINY", TradeSide.SELL, Decimal("0.002"), Decimal("1000"))
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        # PnL = 1000 × (0.002 - 0.001) = 1000 × 0.001 = 1.00
        assert results[0].pnl == Decimal("1.00")

    # ===== TEST CASE 4: SHORT SELLING PREVENTION =====

    def test_short_selling_no_positions(self):
        """Test that selling without any buy positions raises error."""
        trades = [
            Trade(100, "SHORT", TradeSide.SELL, Decimal("100.00"), Decimal("10"))
        ]

        with pytest.raises(typer.Exit) as exc_info:
            with patch('typer.echo'):
                self.fifo_calculator.process_trades(trades)

        error_message = str(exc_info.value)
        assert "Short selling detected" in error_message
        assert "SHORT" in error_message
        assert "timestamp=100" in error_message

    def test_short_selling_insufficient_positions(self):
        """Test that selling more than available positions raises error."""
        trades = [
            Trade(100, "INSUF", TradeSide.BUY, Decimal("50.00"), Decimal("5")),
            Trade(101, "INSUF", TradeSide.SELL, Decimal("60.00"), Decimal("10"))
            # Trying to sell 10 when only 5 available
        ]

        with pytest.raises(typer.Exit) as exc_info:
            with patch('typer.echo'):
                self.fifo_calculator.process_trades(trades)

        error_message = str(exc_info.value)
        assert "Short selling detected" in error_message
        assert "INSUF" in error_message
        assert "timestamp=101" in error_message

    def test_short_selling_after_partial_consumption(self):
        """Test short selling detection after positions are partially consumed."""
        trades = [
            Trade(100, "PART", TradeSide.BUY, Decimal("100.00"), Decimal("20")),
            Trade(101, "PART", TradeSide.SELL, Decimal("110.00"), Decimal("15")),  # Valid: leaves 5
            Trade(102, "PART", TradeSide.SELL, Decimal("120.00"), Decimal("10"))
            # Invalid: trying to sell 10 when only 5 left
        ]

        with pytest.raises(typer.Exit) as exc_info:
            with patch('typer.echo'):
                self.fifo_calculator.process_trades(trades)

        error_message = str(exc_info.value)
        assert "Short selling detected" in error_message
        assert "PART" in error_message
        assert "timestamp=102" in error_message

    def test_short_selling_multiple_symbols_isolation(self):
        """Test that short selling detection works correctly with multiple symbols."""
        trades = [
            Trade(100, "GOOD", TradeSide.BUY, Decimal("100.00"), Decimal("10")),
            Trade(101, "BAD", TradeSide.BUY, Decimal("200.00"), Decimal("5")),
            Trade(102, "GOOD", TradeSide.SELL, Decimal("110.00"), Decimal("5")),  # Valid
            Trade(103, "BAD", TradeSide.SELL, Decimal("220.00"), Decimal("10"))  # Invalid: only 5 available
        ]

        with pytest.raises(typer.Exit) as exc_info:
            with patch('typer.echo'):
                self.fifo_calculator.process_trades(trades)

        error_message = str(exc_info.value)
        assert "Short selling detected" in error_message
        assert "BAD" in error_message
        assert "timestamp=103" in error_message

    def test_valid_exact_position_consumption(self):
        """Test that selling exactly the available quantity works correctly."""
        trades = [
            Trade(100, "EXACT", TradeSide.BUY, Decimal("100.00"), Decimal("10")),
            Trade(101, "EXACT", TradeSide.BUY, Decimal("105.00"), Decimal("5")),
            Trade(102, "EXACT", TradeSide.SELL, Decimal("110.00"), Decimal("15"))  # Exactly matches total positions
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        # Should succeed without error
        assert len(results) == 1
        # FIFO: 10×(110-100) + 5×(110-105) = 100 + 25 = 125
        assert results[0].pnl == Decimal("125.00")

    # ===== ADDITIONAL EDGE CASES =====

    def test_empty_trades_list(self):
        """Test processing empty trades list."""
        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades([])

        assert len(results) == 0

    def test_only_buy_trades(self):
        """Test processing only buy trades (no PnL results)."""
        trades = [
            Trade(100, "ONLY_BUY", TradeSide.BUY, Decimal("100.00"), Decimal("10")),
            Trade(101, "ONLY_BUY", TradeSide.BUY, Decimal("105.00"), Decimal("5"))
        ]

        with patch('typer.echo'):
            results = self.fifo_calculator.process_trades(trades)

        assert len(results) == 0

    def test_calculator_state_reset(self):
        """Test that calculator state is properly reset between process_trades calls."""
        trades1 = [
            Trade(100, "RESET", TradeSide.BUY, Decimal("100.00"), Decimal("10")),
            Trade(101, "RESET", TradeSide.SELL, Decimal("110.00"), Decimal("5"))
        ]

        trades2 = [
            Trade(200, "RESET", TradeSide.BUY, Decimal("200.00"), Decimal("8")),
            Trade(201, "RESET", TradeSide.SELL, Decimal("220.00"), Decimal("3"))
        ]

        with patch('typer.echo'):
            results1 = self.fifo_calculator.process_trades(trades1)
            results2 = self.fifo_calculator.process_trades(trades2)

        # First run should have 1 result => 5*(110-100) = 50
        assert len(results1) == 1
        assert results1[0].pnl == Decimal("50.00")

        # Second run should have 1 result and not be affected by first run. => 3*(220-200) = 60
        assert len(results2) == 1
        assert results2[0].pnl == Decimal("60.00")

    # ===== OUTPUT FORMATTING TEST =====

    def test_output_formatting(self):
        """Test that the PnL calculator outputs correctly formatted CSV results."""
        trades = [
            Trade(100, "AAPL", TradeSide.BUY, Decimal("150.00"), Decimal("10")),
            Trade(101, "MSFT", TradeSide.BUY, Decimal("250.333"), Decimal("5")),
            Trade(102, "AAPL", TradeSide.SELL, Decimal("155.50"), Decimal("10")),
            Trade(103, "MSFT", TradeSide.SELL, Decimal("260.777"), Decimal("5"))
        ]

        # Capture the typer.echo output
        captured_output = []
        
        def mock_echo(message):
            captured_output.append(message)
        
        with patch('typer.echo', side_effect=mock_echo):
            results = self.fifo_calculator.process_trades(trades)

        # Verify we have the expected number of results
        assert len(results) == 2

        # Verify the captured output format
        expected_output = [
            "TIMESTAMP,SYMBOL,PNL",
            "102,AAPL,55.00",  # 10×(155.50-150.00) = 55.00
            "103,MSFT,52.22"   # 5×(260.777-250.333) = 52.22 (rounded)
        ]
        
        assert captured_output == expected_output
        
        # Verify individual formatting elements
        assert captured_output[0] == "TIMESTAMP,SYMBOL,PNL"  # Header format
        assert "102,AAPL,55.00" in captured_output  # Timestamp, symbol, 2-decimal PnL
        assert "103,MSFT,52.22" in captured_output  # Proper decimal rounding

    def test_fifo_lifo_pnl_equivalence_when_fully_closed(self):
        """
        Test that when total bought quantity equals total sold quantity per symbol,
        the sum of FIFO PnL equals the sum of LIFO PnL for each symbol.
        
        Regardless of matching order, the total PnL should be the same when all positions are fully closed.
        """
        trades = [
            # AAPL trades - fully closed positions
            Trade(100, "AAPL", TradeSide.BUY, Decimal("100.00"), Decimal("10")),   # Buy 10 @ 100
            Trade(101, "AAPL", TradeSide.BUY, Decimal("110.00"), Decimal("15")),   # Buy 15 @ 110  
            Trade(102, "AAPL", TradeSide.BUY, Decimal("105.00"), Decimal("5")),    # Buy 5 @ 105
            Trade(103, "AAPL", TradeSide.SELL, Decimal("120.00"), Decimal("20")),  # Sell 20 @ 120
            Trade(104, "AAPL", TradeSide.SELL, Decimal("115.00"), Decimal("10")),  # Sell 10 @ 115
            # Total AAPL: Buy 30, Sell 30 (fully closed)
            
            # MSFT trades - fully closed positions  
            Trade(105, "MSFT", TradeSide.BUY, Decimal("200.00"), Decimal("8")),    # Buy 8 @ 200
            Trade(106, "MSFT", TradeSide.BUY, Decimal("210.00"), Decimal("12")),   # Buy 12 @ 210
            Trade(107, "MSFT", TradeSide.SELL, Decimal("220.00"), Decimal("15")),  # Sell 15 @ 220
            Trade(108, "MSFT", TradeSide.SELL, Decimal("205.00"), Decimal("5")),   # Sell 5 @ 205
            # Total MSFT: Buy 20, Sell 20 (fully closed)
            
            # GOOGL trades - fully closed positions
            Trade(109, "GOOGL", TradeSide.BUY, Decimal("2500.00"), Decimal("3")),  # Buy 3 @ 2500
            Trade(110, "GOOGL", TradeSide.BUY, Decimal("2600.00"), Decimal("2")),  # Buy 2 @ 2600
            Trade(111, "GOOGL", TradeSide.SELL, Decimal("2700.00"), Decimal("5"))  # Sell 5 @ 2700
            # Total GOOGL: Buy 5, Sell 5 (fully closed)
        ]

        # Calculate FIFO PnL
        with patch('typer.echo'):
            fifo_results = self.fifo_calculator.process_trades(trades)

        # Calculate LIFO PnL  
        with patch('typer.echo'):
            lifo_results = self.lifo_calculator.process_trades(trades)

        # Group results by symbol for both methods
        fifo_pnl_by_symbol = {}
        for result in fifo_results:
            if result.symbol not in fifo_pnl_by_symbol:
                fifo_pnl_by_symbol[result.symbol] = Decimal('0')
            fifo_pnl_by_symbol[result.symbol] += result.pnl

        lifo_pnl_by_symbol = {}
        for result in lifo_results:
            if result.symbol not in lifo_pnl_by_symbol:
                lifo_pnl_by_symbol[result.symbol] = Decimal('0')
            lifo_pnl_by_symbol[result.symbol] += result.pnl

        # Verify that both methods have the same symbols
        assert set(fifo_pnl_by_symbol.keys()) == set(lifo_pnl_by_symbol.keys())

        # Verify that total PnL per symbol is equal between FIFO and LIFO
        for symbol in fifo_pnl_by_symbol.keys():
            fifo_total = fifo_pnl_by_symbol[symbol]
            lifo_total = lifo_pnl_by_symbol[symbol]
            
            # Both should be equal when positions are fully closed
            assert fifo_total == lifo_total, f"Symbol {symbol}: FIFO PnL ({fifo_total}) != LIFO PnL ({lifo_total})"

        # Verify expected calculations for verification
        # AAPL: Total bought cost = 10×100 + 15×110 + 5×105 = 1000 + 1650 + 525 = 3175
        #       Total sold revenue = 20×120 + 10×115 = 2400 + 1150 = 3550  
        #       Expected PnL = 3550 - 3175 = 375
        expected_aapl_pnl = Decimal("375.00")
        assert fifo_pnl_by_symbol["AAPL"] == expected_aapl_pnl
        assert lifo_pnl_by_symbol["AAPL"] == expected_aapl_pnl

        # MSFT: Total bought cost = 8×200 + 12×210 = 1600 + 2520 = 4120
        #       Total sold revenue = 15×220 + 5×205 = 3300 + 1025 = 4325
        #       Expected PnL = 4325 - 4120 = 205  
        expected_msft_pnl = Decimal("205.00")
        assert fifo_pnl_by_symbol["MSFT"] == expected_msft_pnl
        assert lifo_pnl_by_symbol["MSFT"] == expected_msft_pnl

        # GOOGL: Total bought cost = 3×2500 + 2×2600 = 7500 + 5200 = 12700
        #        Total sold revenue = 5×2700 = 13500
        #        Expected PnL = 13500 - 12700 = 800
        expected_googl_pnl = Decimal("800.00")
        assert fifo_pnl_by_symbol["GOOGL"] == expected_googl_pnl
        assert lifo_pnl_by_symbol["GOOGL"] == expected_googl_pnl

        # Verify we have results for all expected symbols
        expected_symbols = {"AAPL", "MSFT", "GOOGL"}
        assert set(fifo_pnl_by_symbol.keys()) == expected_symbols
        assert set(lifo_pnl_by_symbol.keys()) == expected_symbols

