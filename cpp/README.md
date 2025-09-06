# PnL Calculator (C++)

C++ implementation of a Profit and Loss (PnL) calculator supporting **FIFO** (default) and **LIFO** accounting.  
It processes trade data from CSV and outputs PnL results as CSV to standard output.

## Requirements

- C++17 or newer
- g++ >= 13.3.0
- CMake >= 3.28.3
- Git

## Build

### Using g++

```bash
g++ -O3 -std=c++20 -DNDEBUG -o pnl_calc src/main.cpp
```