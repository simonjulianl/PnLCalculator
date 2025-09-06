#pragma once

#include "trade.hpp"
#include <vector>
#include <deque>
#include <unordered_map>
#include <string>
#include <iostream>

enum class AccountingMethod {
  FIFO,
  LIFO
};

class Position {
public:
  int timestamp;
  double price;
  double quantity;

  Position(int timestamp, double price, double quantity);

  [[nodiscard]] std::string to_string() const;
};

class PnLResult {
public:
  int timestamp;
  std::string symbol;
  double pnl;

  PnLResult(int timestamp, const std::string &symbol, double pnl);

  [[nodiscard]] std::string to_string() const;
};

class PnLCalculator {
  std::unordered_map<std::string, std::deque<Position> > positions;
  AccountingMethod accounting_method;
  std::vector<PnLResult> pnl_results;
  static constexpr double doubleTolerance = 1e-12;

public:
  explicit PnLCalculator(AccountingMethod accounting_method);

  /**
   * Process a list of trades and calculate PnL using specified accounting method.
   *
   * @param trades Vector of Trade objects to process
   * @return Vector of PnLResult objects
   */
  std::vector<PnLResult> process_trades(const std::vector<Trade> &trades);

private:
  /**
   * Process a single trade and calculate PnL if applicable.
   *
   * @param trade The trade to process
   */
  void process_single_trade(const Trade &trade);

  /**
   * Calculate PnL for a sell trade by matching against buy positions.
   *
   * @param sell_trade The sell trade to process
   * @return PnLResult for this sell trade
   */
  PnLResult match_and_obtain_pnl_result(const Trade &sell_trade);

  /**
   * Output PnL results to standard output in CSV format.
   *
   * @param pnl_results Vector of PnLResult objects
   */
  static void output_pnl_results(const std::vector<PnLResult> &pnl_results);
};

// Stream operators for easy printing
std::ostream &operator<<(std::ostream &os, const Position &position);
std::ostream &operator<<(std::ostream &os, const PnLResult &result);
std::ostream &operator<<(std::ostream &os, const AccountingMethod &accounting_method);
