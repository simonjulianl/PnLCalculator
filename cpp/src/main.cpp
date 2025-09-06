#include "CLI/CLI.hpp"
#include "csv_parser.hpp"
#include <string>
#include <iostream>
#include <vector>

int main(int argc, char **argv) {
  std::string input_file;
  std::string default_method_str = "fifo";
  bool verbose = false;

  CLI::App app{
    "PnL Calculator - Compute PnL from CSV using FIFO/LIFO accounting."
  };

  app.add_option("input_file",
                 input_file,
                 "Path to the CSV file containing trade data")
      ->required();

  app.add_option("-m,--method",
                 default_method_str,
                 "Accounting method: 'fifo' or 'lifo' (default: fifo)")
      ->check(CLI::IsMember({"fifo", "lifo"}));

  app.add_flag("-v,--verbose", verbose, "Enable verbose (debug) logging");

  try {
    app.parse(argc, argv);
  } catch (const CLI::ParseError &e) {
    return app.exit(e);
  }

  // Parse the CSV file
  try {
    const std::vector<Trade> trades = CSVParser::parse_file(input_file);

    if (verbose) {
      std::cout << "Successfully parsed " << trades.size() << " trades from " << input_file << std::endl;
      std::cout << "Calculating PnL using " << default_method_str << " accounting method" << std::endl;

      std::cout << "First few trades:" << std::endl;
      for (size_t i = 0; i < std::min(static_cast<size_t>(5), trades.size()); ++i) {
        std::cout << "  " << trades[i] << std::endl;
      }
    }
  } catch (const CSVParseError &e) {
    std::cerr << "CSV parsing error: " << e.what() << std::endl;
    return 1;
  } catch (const std::exception &e) {
    std::cerr << "Error: " << e.what() << std::endl;
    return 1;
  }

  return 0;
}
