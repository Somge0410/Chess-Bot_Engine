BUILD_DIR := build-openbench
TARGET := Chess-Bot_Engine
EXE ?= Chess-Bot_Engine
# Keep small OpenBench hosts responsive. Override explicitly on larger machines.
BUILD_JOBS ?= 1

ifeq ($(CC),gcc)
CXX := g++
endif

ifeq ($(CC),clang)
CXX := clang++
endif

CXX ?= g++

CONFIGURE = cmake -S . -B $(BUILD_DIR) -G "Unix Makefiles" \
	-DCMAKE_BUILD_TYPE=Release \
	-DBUILD_TESTING=OFF \
	-DENABLE_QSEARCH_DIAGNOSTICS=OFF \
	-DENABLE_SPSA_TUNING=OFF \
	-DCMAKE_CXX_COMPILER=$(CXX)
COMPILE = cmake --build $(BUILD_DIR) --target $(TARGET) --parallel "$(BUILD_JOBS)"

.PHONY: all clean

# Profile-guided build. The training run is "bench", so the profile comes from the
# positions in bench_defaults (src/tools/Default_positions.h). Do not delete BUILD_DIR
# between the two builds: the profile is stored there.

all:
	@echo "OpenBench requested EXE=$(EXE)"
	rm -rf $(BUILD_DIR)
	$(CONFIGURE) -DPGO=GENERATE
	$(COMPILE)
	$(BUILD_DIR)/$(TARGET) bench > /dev/null
	$(CONFIGURE) -DPGO=USE
	$(COMPILE)
	cmake -E copy $(BUILD_DIR)/$(TARGET) $(EXE)

clean:
	rm -rf $(BUILD_DIR) $(EXE)
