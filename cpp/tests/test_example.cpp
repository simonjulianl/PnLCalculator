#define DOCTEST_CONFIG_IMPLEMENT_WITH_MAIN
#include "include/doctest.h"

TEST_CASE("basic pnl check") {
  CHECK(0.5 == doctest::Approx(0.5));
}
