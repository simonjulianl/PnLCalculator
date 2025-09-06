CXX = g++
CXXFLAGS = -O3 -std=c++20 -DNDEBUG -Iinclude
TARGET = pnl_calc
SOURCES := $(wildcard src/*.cpp)
BUILD_DIR = build
OBJECTS = $(SOURCES:src/%.cpp=$(BUILD_DIR)/%.o)

# Test configs
TEST = test_suite
TEST_SOURCES := $(wildcard tests/*.cpp)
PROD_SOURCES_NO_MAIN := $(filter-out src/main.cpp,$(SOURCES))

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

$(TEST): $(TEST_SOURCES) $(PROD_SOURCES_NO_MAIN)
	$(CXX) -std=c++20 -Iinclude -Itests/include -g $^ -o $@

test: $(TEST)
	./$(TEST)

.PHONY: test clean
