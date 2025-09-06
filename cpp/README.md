# PnL Calculator (C++)

C++ implementation of a Profit and Loss (PnL) calculator supporting **FIFO** (default) and **LIFO** accounting.  
It processes trade data from CSV and outputs PnL results as CSV to standard output.

## Requirements

- C++17 or newer
- g++ >= 13.3.0
- CMake >= 3.28.3
- Git

## Build

1. Change to the `cpp` directory: `cd cpp`
2. Run `make`
3. Run the executable: `./pnl_calculator <INPUT_FILE> [--method|-m=accounting method]` where accounting method is either
   `fifo` or `lifo`, default to `fifo`

## Run Tests

1. Change to the `cpp` directory: `cd cpp`
2. Run `make test`