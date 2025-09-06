#include "../include/csv_parser.hpp"
#include <fstream>
#include <filesystem>
#include <algorithm>

std::vector<Trade> CSVParser::parse_file(const std::string &filename) {
  std::vector<Trade> trades;

  // Check if file exists
  if (!std::filesystem::exists(filename)) {
    throw std::runtime_error("Input file '" + filename + "' not found");
  }

  std::ifstream file(filename);
  if (!file.is_open()) {
    throw CSVParseError("Error opening file '" + filename + "'");
  }

  std::string line;
  int row_num = 1;

  // Skip header row (first line is always assumed to be header)
  if (!std::getline(file, line)) {
    throw CSVParseError("Input file '" + filename + "' is empty");
  }

  // Process remaining rows
  while (std::getline(file, line)) {
    row_num++;

    try {
      std::vector<std::string> row = split_csv_line(line);
      Trade trade = parse_trade_row(row, row_num);
      trades.push_back(std::move(trade));
    } catch (const CSVParseError &) {
      throw;
    } catch (const std::exception &e) {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Unexpected error - " + e.what());
    }
  }

  file.close();

  // Verify trades are sorted by timestamp as a guard clause
  verify_timestamp_ordering(trades);

  return trades;
}

Trade CSVParser::parse_trade_row(const std::vector<std::string> &row, const int row_num) {
  if (row.size() != 5) {
    throw CSVParseError("Row " + std::to_string(row_num) + ": Expected 5 columns, got " + std::to_string(row.size()));
  }

  try {
    // Parse and validate timestamp
    const std::string &timestamp_str = row[0];
    if (timestamp_str.empty()) {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Timestamp cannot be empty");
    }
    const int timestamp = std::stoi(timestamp_str);

    // Parse and validate symbol
    const std::string &symbol = row[1];
    if (symbol.empty()) {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Symbol cannot be empty");
    }

    // Parse and validate side
    const std::string &side_str = row[2];
    if (side_str.empty()) {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Side cannot be empty");
    }

    TradeSide side;
    if (side_str[0] == 'B') {
      side = TradeSide::BUY;
    } else if (side_str[0] == 'S') {
      side = TradeSide::SELL;
    } else {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Side must be 'B' or 'S', got '" + side_str + "'");
    }

    // Parse and validate price
    const std::string &price_str = row[3];
    if (price_str.empty()) {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Price cannot be empty");
    }
    const double price = std::stod(price_str);

    if (price <= 0.0) {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Price must be positive, got " + std::to_string(price));
    }

    // Parse and validate quantity
    const std::string &quantity_str = row[4];
    if (quantity_str.empty()) {
      throw CSVParseError("Row " + std::to_string(row_num) + ": Quantity cannot be empty");
    }
    const double quantity = std::stod(quantity_str);

    if (quantity <= 0.0) {
      throw CSVParseError(
        "Row " + std::to_string(row_num) + ": Quantity must be positive, got " + std::to_string(quantity));
    }

    return {timestamp, symbol, side, price, quantity};
  } catch (const CSVParseError &) {
    throw;
  } catch (const std::exception &e) {
    throw CSVParseError("Row " + std::to_string(row_num) + ": Invalid data format - " + e.what());
  }
}

void CSVParser::verify_timestamp_ordering(const std::vector<Trade> &trades) {
  for (size_t i = 1; i < trades.size(); ++i) {
    if (trades[i].timestamp < trades[i - 1].timestamp) {
      throw CSVParseError(
        "Trades are not sorted by timestamp: "
        "timestamp " + std::to_string(trades[i].timestamp) + " at position " + std::to_string(i + 1) + " "
        "comes before timestamp " + std::to_string(trades[i - 1].timestamp) + " at position " + std::to_string(i)
      );
    }
  }
}

std::vector<std::string> CSVParser::split_csv_line(const std::string &line) {
  std::istringstream iss(line);
  std::string field;
  std::vector<std::string> fields;

  while (std::getline(iss, field, ',')) {
    fields.push_back(field);
    field.clear();
  }

  return fields;
}
