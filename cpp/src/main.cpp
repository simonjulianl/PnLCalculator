#include <algorithm>

// TODO: despite being able to compile without ../include, CLion doesn't find the headers... need to fix this if possible
#include "../include/CLI/CLI.hpp"
#include "../include/csv_parser.hpp"
#include "../include/pnl_calculator.hpp"
#include <string>
#include <iostream>
#include <vector>

int main(const int argc, char **argv) {
  std::string input_file;
  std::string method_str = "fifo";
  bool verbose = false;

  CLI::App app{
    "PnL Calculator - Compute PnL from CSV using FIFO/LIFO accounting."
  };

  app.add_option("input_file",
                 input_file,
                 "Path to the CSV file containing trade data")
      ->required();

  app.add_option("-m,--method",
                 method_str,
                 "Accounting method: 'fifo' or 'lifo' (default: fifo)")
      ->check(CLI::IsMember({"fifo", "lifo"}));

  app.add_flag("-v,--verbose", verbose, "Enable verbose (debug) logging");

  try {
    app.parse(argc, argv);
  } catch (const CLI::ParseError &e) {
    return app.exit(e);
  }

  std::string lower_method = method_str;
  std::transform(lower_method.begin(), lower_method.end(), lower_method.begin(), tolower);

  AccountingMethod accounting_method;
  if (lower_method == "fifo") {
    accounting_method = AccountingMethod::FIFO;
  } else if (lower_method == "lifo") {
    accounting_method = AccountingMethod::LIFO;
  }

  // Parse the CSV file
  try {
    const std::vector<Trade> trades = CSVParser::parse_file(input_file);

    if (verbose) {
      std::cout << "Successfully parsed " << trades.size() << " trades from " << input_file << std::endl;
      std::cout << "Calculating PnL using " << accounting_method << " accounting method" << std::endl;

      std::cout << "First few trades:" << std::endl;
      for (size_t i = 0; i < std::min(static_cast<size_t>(5), trades.size()); ++i) {
        std::cout << "  " << trades[i] << std::endl;
      }
    }

    PnLCalculator pnl_calculator(accounting_method);
    pnl_calculator.process_trades(trades);
  } catch (const CSVParseError &e) {
    std::cerr << "CSV parsing error: " << e.what() << std::endl;
    return 1;
  } catch (const std::exception &e) {
    std::cerr << "Error: " << e.what() << std::endl;
    return 1;
  }

  return 0;
}
