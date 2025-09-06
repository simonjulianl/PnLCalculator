#include "../include/pnl_calculator.hpp"
#include <stdexcept>
#include <sstream>
#include <iomanip>
#include <algorithm>

// Position class implementation
Position::Position(const int timestamp, const double price, const double quantity)
  : timestamp(timestamp), price(price), quantity(quantity) {
  if (price <= 0.0) {
    throw std::invalid_argument("Price must be positive");
  }
  if (quantity <= 0.0) {
    throw std::invalid_argument("Quantity must be positive");
  }
}

std::string Position::to_string() const {
  std::ostringstream oss;
  oss << "Position{timestamp=" << timestamp
      << ", price=" << std::fixed << std::setprecision(2) << price
      << ", quantity=" << std::fixed << std::setprecision(2) << quantity << "}";
  return oss.str();
}

// PnLResult class implementation
PnLResult::PnLResult(const int timestamp, const std::string &symbol, const double pnl)
  : timestamp(timestamp), symbol(symbol), pnl(pnl) {
  if (symbol.empty()) {
    throw std::invalid_argument("Symbol cannot be empty");
  }
}

std::string PnLResult::to_string() const {
  std::ostringstream oss;
  oss << "PnLResult{timestamp=" << timestamp
      << ", symbol=" << symbol
      << ", pnl=" << std::fixed << std::setprecision(2) << pnl << "}";
  return oss.str();
}

// PnLCalculator class implementation
PnLCalculator::PnLCalculator(const AccountingMethod accounting_method)
  : accounting_method(accounting_method) {
}

std::vector<PnLResult> PnLCalculator::process_trades(const std::vector<Trade> &trades) {
  // Clear previous results and positions
  pnl_results.clear();
  positions.clear();

  for (const auto &trade : trades) {
    process_single_trade(trade);
  }

  // Output PnL results to stdout
  output_pnl_results(pnl_results);

  // Return a copy of the results
  return pnl_results;
}

void PnLCalculator::process_single_trade(const Trade &trade) {
  const std::string &symbol = trade.symbol;

  // Initialize positions for new symbols
  if (positions.find(symbol) == positions.end()) {
    positions[symbol] = std::deque<Position>();
  }

  switch (trade.side) {
  case TradeSide::BUY: {
    const Position position(trade.timestamp, trade.price, trade.quantity);
    positions[symbol].push_back(position);
    break;
  }
  case TradeSide::SELL: {
    PnLResult pnl_result = match_and_obtain_pnl_result(trade);
    pnl_results.push_back(std::move(pnl_result));
    break;
  }
  }
}

PnLResult PnLCalculator::match_and_obtain_pnl_result(const Trade &sell_trade) {
  const std::string &symbol = sell_trade.symbol;
  double remaining_sell_quantity = sell_trade.quantity;
  double total_pnl = 0.0;

  auto &symbolPositions = positions[symbol];

  while (remaining_sell_quantity > 0.0 && !symbolPositions.empty()) {
    Position *buy_position;

    if (accounting_method == AccountingMethod::FIFO) {
      buy_position = &symbolPositions.front();
    } else {
      // LIFO
      buy_position = &symbolPositions.back();
    }

    const double match_quantity = std::min(remaining_sell_quantity, buy_position->quantity);
    const double pnl = match_quantity * (sell_trade.price - buy_position->price);
    total_pnl += pnl;

    // Update quantities
    remaining_sell_quantity -= match_quantity;
    buy_position->quantity -= match_quantity;

    // Remove position if fully consumed
    if (buy_position->quantity <= doubleTolerance) {
      if (accounting_method == AccountingMethod::FIFO) {
        symbolPositions.pop_front();
      } else {
        // LIFO
        symbolPositions.pop_back();
      }
    }
  }

  if (remaining_sell_quantity > doubleTolerance) {
    // Use small epsilon for floating point comparison
    std::ostringstream error_msg;
    error_msg << "Error: Short selling detected for " << symbol
        << " at timestamp=" << sell_trade.timestamp
        << ", qty=" << std::fixed << std::setprecision(2) << sell_trade.quantity
        << ". No buy positions available left to match sell trade.";
    throw std::runtime_error(error_msg.str());
  }

  // Round to 2 decimal places using banker's rounding
  return {sell_trade.timestamp, symbol, total_pnl};
}

void PnLCalculator::output_pnl_results(const std::vector<PnLResult> &pnl_results) {
  // Output header
  std::cout << "TIMESTAMP,SYMBOL,PNL" << std::endl;

  // Output each PnL result
  for (const auto &result : pnl_results) {
    std::cout << result.timestamp << ","
        << result.symbol << ","
        << std::fixed << std::setprecision(2) << result.pnl << std::endl;
  }
}

// Stream operators
std::ostream &operator<<(std::ostream &os, const Position &position) {
  os << position.to_string();
  return os;
}

std::ostream &operator<<(std::ostream &os, const PnLResult &result) {
  os << result.to_string();
  return os;
}

std::ostream &operator<<(std::ostream &os, const AccountingMethod &method) {
  switch (method) {
  case AccountingMethod::FIFO:
    os << "FIFO";
    break;
  case AccountingMethod::LIFO:
    os << "LIFO";
    break;
  }
  return os;
}
