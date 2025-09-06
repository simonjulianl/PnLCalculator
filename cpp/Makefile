CXX = g++
CXXFLAGS = -O3 -std=c++20 -DNDEBUG -Iinclude
TARGET = pnl_calc
SOURCES = src/main.cpp src/trade.cpp src/csv_parser.cpp
BUILD_DIR = build
OBJECTS = $(SOURCES:src/%.cpp=$(BUILD_DIR)/%.o)

# Build target
$(TARGET): $(BUILD_DIR) $(OBJECTS)
	$(CXX) $(CXXFLAGS) -o $(TARGET) $(OBJECTS)

# Create build directory
$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

# Compile individual source files
$(BUILD_DIR)/%.o: src/%.cpp
	$(CXX) $(CXXFLAGS) -c $< -o $@

# Clean target
clean:
	rm -f $(TARGET)
	rm -rf $(BUILD_DIR)

.PHONY: clean
