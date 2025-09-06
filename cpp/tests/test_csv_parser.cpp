#include <algorithm>

#include "include/doctest.h"
#include "../include/csv_parser.hpp"
#include "../include/trade.hpp"
#include <vector>
#include <string>
#include <filesystem>
#include <map>
#include <set>

// Test precision constant
static constexpr double TEST_EPSILON = 1e-12;

// Helper function to get path to test data files
std::string get_test_data_path(const std::string& filename) {
    return "tests/test_data_csv/" + filename;
}

TEST_CASE("CSV Parser - Valid Trades") {
    SUBCASE("Parse valid_trades.csv - basic valid CSV parsing") {
        std::string file_path = get_test_data_path("valid_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Should parse 5 trades successfully
        CHECK(trades.size() == 5);
        
        // Verify first trade (100,AAPL,B,11.00,15)
        CHECK(trades[0].timestamp == 100);
        CHECK(trades[0].symbol == "AAPL");
        CHECK(trades[0].side == TradeSide::BUY);
        CHECK(trades[0].price == doctest::Approx(11.00).epsilon(TEST_EPSILON));
        CHECK(trades[0].quantity == doctest::Approx(15.0).epsilon(TEST_EPSILON));
        
        // Verify second trade (101,AAPL,B,12.50,10)
        CHECK(trades[1].timestamp == 101);
        CHECK(trades[1].symbol == "AAPL");
        CHECK(trades[1].side == TradeSide::BUY);
        CHECK(trades[1].price == doctest::Approx(12.50).epsilon(TEST_EPSILON));
        CHECK(trades[1].quantity == doctest::Approx(10.0).epsilon(TEST_EPSILON));
        
        // Verify third trade (102,AAPL,B,12.00,5)
        CHECK(trades[2].timestamp == 102);
        CHECK(trades[2].symbol == "AAPL");
        CHECK(trades[2].side == TradeSide::BUY);
        CHECK(trades[2].price == doctest::Approx(12.00).epsilon(TEST_EPSILON));
        CHECK(trades[2].quantity == doctest::Approx(5.0).epsilon(TEST_EPSILON));
        
        // Verify fourth trade (103,AAPL,S,13.00,20)
        CHECK(trades[3].timestamp == 103);
        CHECK(trades[3].symbol == "AAPL");
        CHECK(trades[3].side == TradeSide::SELL);
        CHECK(trades[3].price == doctest::Approx(13.00).epsilon(TEST_EPSILON));
        CHECK(trades[3].quantity == doctest::Approx(20.0).epsilon(TEST_EPSILON));
        
        // Verify fifth trade (104,AAPL,S,12.75,10)
        CHECK(trades[4].timestamp == 104);
        CHECK(trades[4].symbol == "AAPL");
        CHECK(trades[4].side == TradeSide::SELL);
        CHECK(trades[4].price == doctest::Approx(12.75).epsilon(TEST_EPSILON));
        CHECK(trades[4].quantity == doctest::Approx(10.0).epsilon(TEST_EPSILON));
    }
    
    SUBCASE("Valid trades timestamp ordering") {
        std::string file_path = get_test_data_path("valid_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Verify timestamps are in ascending order
        std::vector<int> timestamps;
        for (const auto& trade : trades) {
            timestamps.push_back(trade.timestamp);
        }
        
        std::vector<int> expected_timestamps = {100, 101, 102, 103, 104};
        CHECK(timestamps == expected_timestamps);
        
        // Verify they are sorted
        auto sorted_timestamps = timestamps;
        std::sort(sorted_timestamps.begin(), sorted_timestamps.end());
        CHECK(timestamps == sorted_timestamps);
    }
    
    SUBCASE("Valid trades side parsing") {
        std::string file_path = get_test_data_path("valid_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // First 3 trades should be buys, last 2 should be sells
        CHECK(trades[0].side == TradeSide::BUY);
        CHECK(trades[1].side == TradeSide::BUY);
        CHECK(trades[2].side == TradeSide::BUY);
        CHECK(trades[3].side == TradeSide::SELL);
        CHECK(trades[4].side == TradeSide::SELL);
    }
    
    SUBCASE("Valid trades decimal precision") {
        std::string file_path = get_test_data_path("valid_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Verify decimal precision is preserved
        CHECK(trades[0].price == doctest::Approx(11.00).epsilon(TEST_EPSILON));
        CHECK(trades[1].price == doctest::Approx(12.50).epsilon(TEST_EPSILON));
        CHECK(trades[4].price == doctest::Approx(12.75).epsilon(TEST_EPSILON));
        
        // Verify quantities are parsed correctly
        CHECK(trades[0].quantity == doctest::Approx(15.0).epsilon(TEST_EPSILON));
        CHECK(trades[1].quantity == doctest::Approx(10.0).epsilon(TEST_EPSILON));
        CHECK(trades[2].quantity == doctest::Approx(5.0).epsilon(TEST_EPSILON));
    }
}

TEST_CASE("CSV Parser - Multi Symbol Trades") {
    SUBCASE("Parse multi_symbol_trades.csv - multiple symbols") {
        std::string file_path = get_test_data_path("multi_symbol_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Should parse 8 trades successfully
        CHECK(trades.size() == 8);
        
        // Verify different symbols are parsed correctly
        std::vector<std::string> expected_symbols = {"AAPL", "MSFT", "GOOGL", "AAPL", "MSFT", "GOOGL", "TSLA", "TSLA"};
        std::vector<std::string> actual_symbols;
        for (const auto& trade : trades) {
            actual_symbols.push_back(trade.symbol);
        }
        CHECK(actual_symbols == expected_symbols);
        
        // Verify unique symbols
        std::set unique_symbols(actual_symbols.begin(), actual_symbols.end());
        std::set<std::string> expected_unique = {"AAPL", "MSFT", "GOOGL", "TSLA"};
        CHECK(unique_symbols == expected_unique);
    }
    
    SUBCASE("Multi symbol trades price ranges") {
        std::string file_path = get_test_data_path("multi_symbol_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Verify different price ranges
        std::vector<double> prices;
        for (const auto& trade : trades) {
            prices.push_back(trade.price);
        }
        
        // Check for expected prices
        CHECK(std::find_if(prices.begin(), prices.end(), 
              [](double p) { return std::abs(p - 150.00) < TEST_EPSILON; }) != prices.end());
        CHECK(std::find_if(prices.begin(), prices.end(), 
              [](double p) { return std::abs(p - 151.00) < TEST_EPSILON; }) != prices.end());
        CHECK(std::find_if(prices.begin(), prices.end(), 
              [](double p) { return std::abs(p - 250.00) < TEST_EPSILON; }) != prices.end());
        CHECK(std::find_if(prices.begin(), prices.end(), 
              [](double p) { return std::abs(p - 2500.00) < TEST_EPSILON; }) != prices.end());
    }
    
    SUBCASE("Multi symbol trades timestamp ordering") {
        std::string file_path = get_test_data_path("multi_symbol_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Verify timestamps are in ascending order
        std::vector<int> timestamps;
        for (const auto& trade : trades) {
            timestamps.push_back(trade.timestamp);
        }
        
        std::vector<int> expected_timestamps = {100, 101, 102, 103, 104, 105, 106, 107};
        CHECK(timestamps == expected_timestamps);
        
        auto sorted_timestamps = timestamps;
        std::sort(sorted_timestamps.begin(), sorted_timestamps.end());
        CHECK(timestamps == sorted_timestamps);
    }
}

TEST_CASE("CSV Parser - Error Handling") {
    SUBCASE("File not found") {
        CHECK_THROWS_AS(CSVParser::parse_file("nonexistent_file.csv"), std::runtime_error);
    }
    
    SUBCASE("Invalid column count") {
        std::string file_path = get_test_data_path("invalid_column_count.csv");
        CHECK_THROWS_AS(CSVParser::parse_file(file_path), CSVParseError);
    }
    
    SUBCASE("Invalid timestamp ordering") {
        std::string file_path = get_test_data_path("unordered_timestamps.csv");
        CHECK_THROWS_AS(CSVParser::parse_file(file_path), CSVParseError);
    }
}

TEST_CASE("CSV Parser - Integration Tests") {
    SUBCASE("Integration with valid_trades.csv format matching sample data") {
        std::string file_path = get_test_data_path("valid_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Verify the trades match expected sample format
        struct ExpectedTrade {
            int timestamp;
            std::string symbol;
            TradeSide side;
            double price;
            double quantity;
        };
        
        std::vector<ExpectedTrade> expected_trades = {
            {100, "AAPL", TradeSide::BUY, 11.00, 15.0},
            {101, "AAPL", TradeSide::BUY, 12.50, 10.0},
            {102, "AAPL", TradeSide::BUY, 12.00, 5.0},
            {103, "AAPL", TradeSide::SELL, 13.00, 20.0},
            {104, "AAPL", TradeSide::SELL, 12.75, 10.0}
        };
        
        CHECK(trades.size() == expected_trades.size());
        
        for (size_t i = 0; i < expected_trades.size(); ++i) {
            CHECK(trades[i].timestamp == expected_trades[i].timestamp);
            CHECK(trades[i].symbol == expected_trades[i].symbol);
            CHECK(trades[i].side == expected_trades[i].side);
            CHECK(trades[i].price == doctest::Approx(expected_trades[i].price).epsilon(TEST_EPSILON));
            CHECK(trades[i].quantity == doctest::Approx(expected_trades[i].quantity).epsilon(TEST_EPSILON));
        }
    }
    
    SUBCASE("Integration with multi_symbol_trades.csv for complex scenarios") {
        std::string file_path = get_test_data_path("multi_symbol_trades.csv");
        auto trades = CSVParser::parse_file(file_path);
        
        // Verify complex multi-symbol scenario
        CHECK(trades.size() == 8);
        
        // Verify symbols distribution
        std::map<std::string, int> symbol_counts;
        for (const auto& trade : trades) {
            symbol_counts[trade.symbol]++;
        }
        
        CHECK(symbol_counts["AAPL"] == 2);  // 2 AAPL trades
        CHECK(symbol_counts["MSFT"] == 2);  // 2 MSFT trades
        CHECK(symbol_counts["GOOGL"] == 2); // 2 GOOGL trades
        CHECK(symbol_counts["TSLA"] == 2);  // 2 TSLA trades
        
        // Verify timestamp ordering across all symbols
        std::vector<int> timestamps;
        for (const auto& trade : trades) {
            timestamps.push_back(trade.timestamp);
        }
        auto sorted_timestamps = timestamps;
        std::sort(sorted_timestamps.begin(), sorted_timestamps.end());
        CHECK(timestamps == sorted_timestamps);
        
        // Verify price ranges are reasonable for each symbol
        for (const auto& trade : trades) {
            if (trade.symbol == "AAPL") {
                CHECK(trade.price >= 150.0);
                CHECK(trade.price <= 160.0);
            } else if (trade.symbol == "MSFT") {
                CHECK(trade.price >= 250.0);
                CHECK(trade.price <= 260.0);
            } else if (trade.symbol == "GOOGL") {
                CHECK(trade.price >= 2500.0);
                CHECK(trade.price <= 2520.0);
            } else if (trade.symbol == "TSLA") {
                CHECK(trade.price >= 800.0);
                CHECK(trade.price <= 810.0);
            }
        }
    }
}
