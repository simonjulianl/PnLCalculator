#pragma once

#include <string>
#include <iostream>

enum class TradeSide {
  BUY = 'B',
  SELL = 'S'
};

class Trade {
public:
  int timestamp;
  std::string symbol;
  TradeSide side;
  double price; // use double instead of fixed point representation using decimal for now
  double quantity;

  // TODO: find Decimal library for cpp
  Trade(int timestamp, const std::string &symbol, TradeSide side, double price, double quantity);

  [[nodiscard]] std::string to_string() const;
};

// Stream operator for easy printing
std::ostream &operator<<(std::ostream &os, const Trade &trade);
