#pragma once

#include "trade.hpp"
#include <vector>
#include <string>
#include <stdexcept>

class CSVParseError final : public std::runtime_error {
public:
  explicit CSVParseError(const std::string &message) : std::runtime_error(message) {
  }
};

class CSVParser {
public:
  /**
   * Parse a CSV file and return a vector of Trade objects.
   *
   * @param filename Path to the CSV file containing trade data
   * @return Vector of Trade objects sorted by timestamp
   * @throws std::runtime_error If the file doesn't exist
   * @throws CSVParseError If the CSV format is invalid or contains invalid data
   */
  static std::vector<Trade> parse_file(const std::string &filename);

private:
  /**
   * Parse a single CSV row into a Trade object.
   *
   * @param row Vector of CSV values [timestamp, symbol, side, price, quantity]
   * @param row_num Row number for error reporting
   * @return Trade object
   * @throws CSVParseError If the row format is invalid
   */
  static Trade parse_trade_row(const std::vector<std::string> &row, int row_num);

  /**
   * Verify that trades are sorted by timestamp in non-decreasing order.
   *
   * @param trades Vector of Trade objects to verify
   * @throws CSVParseError If trades are not properly sorted
   */
  static void verify_timestamp_ordering(const std::vector<Trade> &trades);

  /**
   * Split a CSV line into fields, handling quoted fields and escaping.
   *
   * @param line The CSV line to split
   * @return Vector of field strings
   */
  static std::vector<std::string> split_csv_line(const std::string &line);
};
