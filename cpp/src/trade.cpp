#include "../include/trade.hpp"
#include <sstream>
#include <stdexcept>

Trade::Trade(const int timestamp,
             const std::string &symbol,
             const TradeSide side,
             const double price,
             const double quantity)
  : timestamp(timestamp), symbol(symbol), side(side), price(price), quantity(quantity) {
  // Validation
  if (symbol.empty()) {
    throw std::invalid_argument("Symbol cannot be empty");
  }
  if (price <= 0.0) {
    throw std::invalid_argument("Price must be positive");
  }
  if (quantity <= 0.0) {
    throw std::invalid_argument("Quantity must be positive");
  }
}

std::string Trade::to_string() const {
  std::ostringstream oss;
  oss << "Trade{timestamp=" << timestamp
      << ", symbol=" << symbol
      << ", side=" << static_cast<char>(side)
      << ", price=" << price
      << ", quantity=" << quantity << "}";
  return oss.str();
}

std::ostream &operator<<(std::ostream &os, const Trade &trade) {
  os << trade.to_string();
  return os;
}
