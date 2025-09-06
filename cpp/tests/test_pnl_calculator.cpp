#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include "include/doctest.h"
#include "../include/pnl_calculator.hpp"
#include "../include/trade.hpp"
#include <vector>

// Test precision constant
static constexpr double TEST_EPSILON = 1e-12;

// Helper function to create trades easily
Trade make_trade(const int timestamp, const std::string& symbol, const TradeSide side, const double price, const double quantity) {
    return Trade(timestamp, symbol, side, price, quantity);
}

// Helper function to check PnL results with tolerance
void check_pnl_result(const PnLResult& result, int expected_timestamp, const std::string& expected_symbol, double expected_pnl) {
    CHECK(result.timestamp == expected_timestamp);
    CHECK(result.symbol == expected_symbol);
    CHECK(result.pnl == doctest::Approx(expected_pnl).epsilon(TEST_EPSILON));
}

TEST_CASE("Single Symbol FIFO Basic") {
    SUBCASE("Basic FIFO calculation with single symbol (matches sample data)") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "AAPL", TradeSide::BUY, 11.00, 15),
            make_trade(101, "AAPL", TradeSide::BUY, 12.50, 10),
            make_trade(102, "AAPL", TradeSide::BUY, 12.00, 5),
            make_trade(103, "AAPL", TradeSide::SELL, 13.00, 20),
            make_trade(104, "AAPL", TradeSide::SELL, 12.75, 10)
        };
        
        auto results = calculator.process_trades(trades);
        
        // Should have 2 PnL results (2 sell trades)
        CHECK(results.size() == 2);
        
        // First sell (timestamp 103): 15×(13.00-11.00) + 5×(13.00-12.50) = 30.00 + 2.50 = 32.50
        check_pnl_result(results[0], 103, "AAPL", 32.50);
        
        // Second sell (timestamp 104): 5×(12.75-12.50) + 5×(12.75-12.00) = 1.25 + 3.75 = 5.00
        check_pnl_result(results[1], 104, "AAPL", 5.00);
    }
}

TEST_CASE("Single Symbol LIFO Basic") {
    SUBCASE("Basic LIFO calculation with single symbol") {
        PnLCalculator calculator(AccountingMethod::LIFO);
        
        std::vector trades = {
            make_trade(100, "AAPL", TradeSide::BUY, 11.00, 15),
            make_trade(101, "AAPL", TradeSide::BUY, 12.50, 10),
            make_trade(102, "AAPL", TradeSide::BUY, 12.00, 5),
            make_trade(103, "AAPL", TradeSide::SELL, 13.00, 20),
            make_trade(104, "AAPL", TradeSide::SELL, 12.75, 10)
        };
        
        auto results = calculator.process_trades(trades);
        
        // Should have 2 PnL results (2 sell trades)
        CHECK(results.size() == 2);
        
        // First sell (timestamp 103): 5×(13.00-12.00) + 10×(13.00-12.50) + 5×(13.00-11.00) = 5.00 + 5.00 + 10.00 = 20.00
        check_pnl_result(results[0], 103, "AAPL", 20.00);
        
        // Second sell (timestamp 104): 10×(12.75-11.00) = 17.50
        check_pnl_result(results[1], 104, "AAPL", 17.50);
    }
}

TEST_CASE("Single Symbol Partial Fills") {
    SUBCASE("FIFO with partial fills and position tracking") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "MSFT", TradeSide::BUY, 100.00, 50),
            make_trade(101, "MSFT", TradeSide::SELL, 105.00, 30),  // Partial sell
            make_trade(102, "MSFT", TradeSide::BUY, 102.00, 25),
            make_trade(103, "MSFT", TradeSide::SELL, 108.00, 45)   // Sell remaining + new
        };
        
        auto results = calculator.process_trades(trades);
        
        CHECK(results.size() == 2);
        
        // First sell: 30×(105.00-100.00) = 150.00
        check_pnl_result(results[0], 101, "MSFT", 150.00);
        
        // Second sell: 20×(108.00-100.00) + 25×(108.00-102.00) = 160.00 + 150.00 = 310.00
        check_pnl_result(results[1], 103, "MSFT", 310.00);
    }
}

TEST_CASE("Multiple Symbols FIFO") {
    SUBCASE("FIFO calculation with multiple symbols") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector<Trade> trades = {
            // AAPL trades
            make_trade(100, "AAPL", TradeSide::BUY, 150.00, 10),
            make_trade(101, "AAPL", TradeSide::BUY, 151.00, 5),
            // MSFT trades
            make_trade(102, "MSFT", TradeSide::BUY, 250.00, 20),
            make_trade(103, "MSFT", TradeSide::BUY, 252.00, 15),
            // GOOGL trades
            make_trade(104, "GOOGL", TradeSide::BUY, 2500.00, 2),
            // Sell trades
            make_trade(105, "AAPL", TradeSide::SELL, 155.00, 12),   // 10×5 + 2×4 = 58
            make_trade(106, "MSFT", TradeSide::SELL, 260.00, 25),   // 20×10 + 5×8 = 240
            make_trade(107, "GOOGL", TradeSide::SELL, 2600.00, 1)   // 1×100 = 100
        };
        
        auto results = calculator.process_trades(trades);
        
        CHECK(results.size() == 3);
        
        // AAPL: 10×(155.00-150.00) + 2×(155.00-151.00) = 50.00 + 8.00 = 58.00
        check_pnl_result(results[0], 105, "AAPL", 58.00);
        
        // MSFT: 20×(260.00-250.00) + 5×(260.00-252.00) = 200.00 + 40.00 = 240.00
        check_pnl_result(results[1], 106, "MSFT", 240.00);
        
        // GOOGL: 1×(2600.00-2500.00) = 100.00
        check_pnl_result(results[2], 107, "GOOGL", 100.00);
    }
}

TEST_CASE("Multiple Symbols LIFO") {
    SUBCASE("LIFO calculation with multiple symbols") {
        PnLCalculator calculator(AccountingMethod::LIFO);
        
        std::vector trades = {
            // AAPL trades
            make_trade(100, "AAPL", TradeSide::BUY, 150.00, 10),
            make_trade(101, "AAPL", TradeSide::BUY, 151.00, 5),
            // MSFT trades
            make_trade(102, "MSFT", TradeSide::BUY, 250.00, 20),
            make_trade(103, "MSFT", TradeSide::BUY, 252.00, 15),
            // Sell trades
            make_trade(104, "AAPL", TradeSide::SELL, 155.00, 12),   // LIFO: 5×4 + 7×5 = 55
            make_trade(105, "MSFT", TradeSide::SELL, 260.00, 25)    // LIFO: 15×8 + 10×10 = 220
        };
        
        auto results = calculator.process_trades(trades);
        
        CHECK(results.size() == 2);
        
        // AAPL LIFO: 5×(155.00-151.00) + 7×(155.00-150.00) = 20.00 + 35.00 = 55.00
        check_pnl_result(results[0], 104, "AAPL", 55.00);
        
        // MSFT LIFO: 15×(260.00-252.00) + 10×(260.00-250.00) = 120.00 + 100.00 = 220.00
        check_pnl_result(results[1], 105, "MSFT", 220.00);
    }
}

TEST_CASE("Multiple Symbols Interleaved Trades") {
    SUBCASE("Multiple symbols with interleaved buy/sell trades") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "AAPL", TradeSide::BUY, 100.00, 10),
            make_trade(101, "MSFT", TradeSide::BUY, 200.00, 5),
            make_trade(102, "AAPL", TradeSide::SELL, 110.00, 5),    // PnL: 50.00
            make_trade(103, "MSFT", TradeSide::SELL, 220.00, 3),    // PnL: 60.00
            make_trade(104, "AAPL", TradeSide::BUY, 105.00, 8),
            make_trade(105, "AAPL", TradeSide::SELL, 115.00, 10),   // PnL: 5×15 + 5×10 = 125.00
            make_trade(106, "MSFT", TradeSide::SELL, 210.00, 2)     // PnL: 20.00
        };
        
        auto results = calculator.process_trades(trades);
        
        CHECK(results.size() == 4);
        
        // Verify PnL calculations
        check_pnl_result(results[0], 102, "AAPL", 50.00);
        check_pnl_result(results[1], 103, "MSFT", 60.00);
        check_pnl_result(results[2], 105, "AAPL", 125.00);
        check_pnl_result(results[3], 106, "MSFT", 20.00);
    }
}

TEST_CASE("Decimal Precision Tests") {
    SUBCASE("Decimal precision with rounding") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "TEST", TradeSide::BUY, 10.333, 3),
            make_trade(101, "TEST", TradeSide::SELL, 10.666, 3)
        };
        
        auto results = calculator.process_trades(trades);
        
        // PnL = 3 × (10.666 - 10.333) = 3 × 0.333 = 0.999 ≈ 1.00
        CHECK(results.size() == 1);
        check_pnl_result(results[0], 101, "TEST", 0.999);
    }
    
    SUBCASE("Fractional shares") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "FRAC", TradeSide::BUY, 100.00, 2.5),
            make_trade(101, "FRAC", TradeSide::BUY, 110.00, 1.75),
            make_trade(102, "FRAC", TradeSide::SELL, 120.00, 3.25)
        };
        
        auto results = calculator.process_trades(trades);
        
        // FIFO: 2.5×(120.00-100.00) + 0.75×(120.00-110.00) = 2.5×20 + 0.75×10 = 50.00 + 7.50 = 57.50
        CHECK(results.size() == 1);
        check_pnl_result(results[0], 102, "FRAC", 57.50);
    }
    
    SUBCASE("Very small amounts") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "TINY", TradeSide::BUY, 0.001, 1000),
            make_trade(101, "TINY", TradeSide::SELL, 0.002, 1000)
        };
        
        auto results = calculator.process_trades(trades);
        
        // PnL = 1000 × (0.002 - 0.001) = 1000 × 0.001 = 1.00
        CHECK(results.size() == 1);
        check_pnl_result(results[0], 101, "TINY", 1.00);
    }
}

TEST_CASE("Edge Cases") {
    SUBCASE("Empty trades list") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector<Trade> trades = {};
        auto results = calculator.process_trades(trades);
        
        CHECK(results.size() == 0);
    }
    
    SUBCASE("Only buy trades") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "ONLY_BUY", TradeSide::BUY, 100.00, 10),
            make_trade(101, "ONLY_BUY", TradeSide::BUY, 105.00, 5)
        };
        
        auto results = calculator.process_trades(trades);
        
        CHECK(results.size() == 0);
    }
    
    SUBCASE("Exact position consumption") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades = {
            make_trade(100, "EXACT", TradeSide::BUY, 100.00, 10),
            make_trade(101, "EXACT", TradeSide::BUY, 105.00, 5),
            make_trade(102, "EXACT", TradeSide::SELL, 110.00, 15)  // Exactly matches total positions
        };
        
        auto results = calculator.process_trades(trades);
        
        // Should succeed without error
        CHECK(results.size() == 1);
        // FIFO: 10×(110-100) + 5×(110-105) = 100 + 25 = 125
        check_pnl_result(results[0], 102, "EXACT", 125.00);
    }
}

TEST_CASE("Calculator State Reset") {
    SUBCASE("Calculator state is properly reset between process_trades calls") {
        PnLCalculator calculator(AccountingMethod::FIFO);
        
        std::vector trades1 = {
            make_trade(100, "RESET", TradeSide::BUY, 100.00, 10),
            make_trade(101, "RESET", TradeSide::SELL, 110.00, 5)
        };
        
        std::vector trades2 = {
            make_trade(200, "RESET", TradeSide::BUY, 200.00, 8),
            make_trade(201, "RESET", TradeSide::SELL, 220.00, 3)
        };
        
        auto results1 = calculator.process_trades(trades1);
        auto results2 = calculator.process_trades(trades2);
        
        // First run should have 1 result => 5*(110-100) = 50
        CHECK(results1.size() == 1);
        check_pnl_result(results1[0], 101, "RESET", 50.00);
        
        // Second run should have 1 result and not be affected by first run. => 3*(220-200) = 60
        CHECK(results2.size() == 1);
        check_pnl_result(results2[0], 201, "RESET", 60.00);
    }
}

TEST_CASE("FIFO LIFO PnL Equivalence When Fully Closed") {
    SUBCASE("When total bought equals total sold per symbol, FIFO and LIFO PnL should be equal") {
        std::vector trades = {
            // AAPL trades - fully closed positions
            make_trade(100, "AAPL", TradeSide::BUY, 100.00, 10),   // Buy 10 @ 100
            make_trade(101, "AAPL", TradeSide::BUY, 110.00, 15),   // Buy 15 @ 110  
            make_trade(102, "AAPL", TradeSide::BUY, 105.00, 5),    // Buy 5 @ 105
            make_trade(103, "AAPL", TradeSide::SELL, 120.00, 20),  // Sell 20 @ 120
            make_trade(104, "AAPL", TradeSide::SELL, 115.00, 10),  // Sell 10 @ 115
            // Total AAPL: Buy 30, Sell 30 (fully closed)
            
            // MSFT trades - fully closed positions  
            make_trade(105, "MSFT", TradeSide::BUY, 200.00, 8),    // Buy 8 @ 200
            make_trade(106, "MSFT", TradeSide::BUY, 210.00, 12),   // Buy 12 @ 210
            make_trade(107, "MSFT", TradeSide::SELL, 220.00, 15),  // Sell 15 @ 220
            make_trade(108, "MSFT", TradeSide::SELL, 205.00, 5),   // Sell 5 @ 205
            // Total MSFT: Buy 20, Sell 20 (fully closed)
        };
        
        // Calculate FIFO PnL
        PnLCalculator fifo_calculator(AccountingMethod::FIFO);
        auto fifo_results = fifo_calculator.process_trades(trades);
        
        // Calculate LIFO PnL  
        PnLCalculator lifo_calculator(AccountingMethod::LIFO);
        auto lifo_results = lifo_calculator.process_trades(trades);
        
        // Group results by symbol for both methods
        std::unordered_map<std::string, double> fifo_pnl_by_symbol;
        std::unordered_map<std::string, double> lifo_pnl_by_symbol;
        
        for (const auto& result : fifo_results) {
            fifo_pnl_by_symbol[result.symbol] += result.pnl;
        }
        
        for (const auto& result : lifo_results) {
            lifo_pnl_by_symbol[result.symbol] += result.pnl;
        }
        
        // Verify that total PnL per symbol is equal between FIFO and LIFO
        for (const auto& [symbol, fifo_total] : fifo_pnl_by_symbol) {
            double lifo_total = lifo_pnl_by_symbol[symbol];
            CHECK(fifo_total == doctest::Approx(lifo_total).epsilon(TEST_EPSILON));
        }
        
        // Verify expected calculations
        // AAPL: Total bought cost = 10×100 + 15×110 + 5×105 = 1000 + 1650 + 525 = 3175
        //       Total sold revenue = 20×120 + 10×115 = 2400 + 1150 = 3550  
        //       Expected PnL = 3550 - 3175 = 375
        CHECK(fifo_pnl_by_symbol["AAPL"] == doctest::Approx(375.00).epsilon(TEST_EPSILON));
        CHECK(lifo_pnl_by_symbol["AAPL"] == doctest::Approx(375.00).epsilon(TEST_EPSILON));
        
        // MSFT: Total bought cost = 8×200 + 12×210 = 1600 + 2520 = 4120
        //       Total sold revenue = 15×220 + 5×205 = 3300 + 1025 = 4325
        //       Expected PnL = 4325 - 4120 = 205  
        CHECK(fifo_pnl_by_symbol["MSFT"] == doctest::Approx(205.00).epsilon(TEST_EPSILON));
        CHECK(lifo_pnl_by_symbol["MSFT"] == doctest::Approx(205.00).epsilon(TEST_EPSILON));
    }
}
