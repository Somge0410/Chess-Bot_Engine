cmake_minimum_required(VERSION 3.10)
project(Chess-Bot_Engine LANGUAGES CXX)

include(CTest)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 1. Hardware Optimization Toggle
option(USE_NATIVE_ARCH "Optimize for current CPU" ON)
option(ENABLE_QSEARCH_DIAGNOSTICS "Collect detailed search benchmark diagnostics" OFF)
option(ENABLE_SPSA_TUNING "Build with the SPSA tuning entry point" OFF)
set(PGO "OFF" CACHE STRING "Profile-guided optimization with GCC: OFF, GENERATE or USE")

# 2. Conservative default TT size (in MB).
# GUIs can still select a larger Hash value for long searches.
set(DEFAULT_TT_MB 128)
set(TT_SIZE_MB ${DEFAULT_TT_MB} CACHE STRING "Transposition table size in MB")

# 3. Define the Executable
set(ENGINE_SOURCES
    src/core/fen.cpp
    src/core/notation_utils.cpp
    src/core/position.cpp
    src/core/zobrist.cpp
    src/evaluation/evaluation.cpp
    src/evaluation/weights.cpp
    src/movegen/MoveGenerator.cpp
    src/search/engine.cpp
    src/search/move_ordering.cpp
    src/search/quiescence.cpp
    src/search/search.cpp
    src/search/search_diagnostics.cpp
    src/search/thread_pool.cpp
    src/search/time_manager.cpp
    src/search/transposition_table.cpp
    src/tools/benchmark.cpp
    src/tools/perft.cpp
    src/uci/uci.cpp
)

if(ENABLE_SPSA_TUNING)
    list(APPEND ENGINE_SOURCES
        "src/SPSA Tuning/main.cpp"
        "src/SPSA Tuning/tuner.cpp"
        "src/SPSA Tuning/threadpool.cpp"
        "src/SPSA Tuning/TuneEval.cpp"
    )
else()
    list(APPEND ENGINE_SOURCES src/app/main.cpp)
endif()

add_executable(Chess-Bot_Engine ${ENGINE_SOURCES} "src/evaluation/eval_context.h" "src/evaluation/pawns.cpp" "src/evaluation/pawn_table.h" "src/evaluation/pawn_table.cpp" "src/evaluation/king_safety.cpp" "src/evaluation/pieces.cpp" "src/evaluation/trace.h" "src/evaluation/eval_internal.h")

target_include_directories(Chess-Bot_Engine PRIVATE
    include
    src/app
    src/core
    src/evaluation
    src/movegen
    src/search
    src/tools
    src/uci
    src/generated
)

if(BUILD_TESTING)
    # Keep the historical target name so existing Visual Studio/CMake launch
    # configurations continue to work. Its main is regression.cpp, so this
    # executable now runs every regression suite, not only perft.
    add_executable(Chess-Bot_PerftTests
        src/tests/regression.cpp
        src/tests/perft_tests.cpp
        src/tests/make_undo_test.cpp
        src/tests/tactical_tests.cpp
        src/tests/pawn_table_tests.cpp
        src/core/fen.cpp
        src/core/notation_utils.cpp
        src/core/position.cpp
        src/core/zobrist.cpp
        src/evaluation/evaluation.cpp
        src/evaluation/weights.cpp
        src/movegen/MoveGenerator.cpp
        src/search/engine.cpp
        src/search/move_ordering.cpp
        src/search/quiescence.cpp
        src/search/search.cpp
        src/search/search_diagnostics.cpp
        src/search/thread_pool.cpp
        src/search/time_manager.cpp
        src/search/transposition_table.cpp
        src/tools/perft.cpp
     "src/evaluation/eval_context.h" "src/evaluation/pawns.cpp" "src/evaluation/pawn_table.h" "src/evaluation/pawn_table.cpp" "src/evaluation/king_safety.cpp" "src/evaluation/pieces.cpp" "src/evaluation/trace.h" "src/evaluation/eval_internal.h")

    target_include_directories(Chess-Bot_PerftTests PRIVATE
        src/tests
        src/core
        src/evaluation
        src/movegen
        src/search
        src/tools
        src/uci
        src/generated
    )

    target_compile_definitions(Chess-Bot_PerftTests PRIVATE
        ENABLE_QSEARCH_DIAGNOSTICS=$<BOOL:${ENABLE_QSEARCH_DIAGNOSTICS}>
    )

    add_test(NAME pawn-table COMMAND Chess-Bot_PerftTests pawn-table)
    set_tests_properties(pawn-table PROPERTIES LABELS "regression;evaluation;pawn-table")

    add_test(NAME regression COMMAND Chess-Bot_PerftTests)
    set_tests_properties(regression PROPERTIES
        LABELS "regression;perft;make-undo;tactical;self-play;slow"
        RUN_SERIAL TRUE
    )
endif()

# 4. Pass build options as compile definitions
target_compile_definitions(Chess-Bot_Engine PRIVATE
    DEFAULT_TT_MB=${TT_SIZE_MB}
    ENABLE_QSEARCH_DIAGNOSTICS=$<BOOL:${ENABLE_QSEARCH_DIAGNOSTICS}>
)

# 5. Git version info
find_package(Git QUIET)

if(GIT_FOUND)
    execute_process(
        COMMAND ${GIT_EXECUTABLE} rev-parse --short HEAD
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
        OUTPUT_VARIABLE GIT_COMMIT
        OUTPUT_STRIP_TRAILING_WHITESPACE
    )
    execute_process(
        COMMAND ${GIT_EXECUTABLE} rev-parse --abbrev-ref HEAD
        WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
        OUTPUT_VARIABLE GIT_BRANCH
        OUTPUT_STRIP_TRAILING_WHITESPACE
    )
else()
    set(GIT_COMMIT "unknown_commit")
    set(GIT_BRANCH "unknown_branch")
endif()

target_compile_definitions(Chess-Bot_Engine PRIVATE
    GIT_COMMIT="${GIT_COMMIT}"
    GIT_BRANCH="${GIT_BRANCH}"
)

# 6. Apply optimization flags per compiler / platform
if(MSVC)
    # --- Release: maximum speed ---
    set(RELEASE_FLAGS /O2 /GL /Oi /Ot /Ob2 /DNDEBUG /Gy)
    if(USE_NATIVE_ARCH)
        list(APPEND RELEASE_FLAGS /arch:AVX2)
    endif()

    target_compile_options(Chess-Bot_Engine PRIVATE
        $<$<CONFIG:Release>:${RELEASE_FLAGS}>
    )
    target_link_options(Chess-Bot_Engine PRIVATE
        $<$<CONFIG:Release>:/LTCG /OPT:REF /OPT:ICF>
    )

    # --- RelWithDebInfo: optimized + good symbols for VS2022 CPU sampling (no /GL,/LTCG,/PROFILE) ---
    target_compile_options(Chess-Bot_Engine PRIVATE
        $<$<CONFIG:RelWithDebInfo>:/O2 /Oi /Ot /Ob1 /DNDEBUG /Zi /Zo>
    )
    target_link_options(Chess-Bot_Engine PRIVATE
        $<$<CONFIG:RelWithDebInfo>:/DEBUG:FULL /OPT:REF /OPT:ICF /INCREMENTAL:NO>
    )

    if(USE_NATIVE_ARCH)
        target_compile_options(Chess-Bot_Engine PRIVATE
            $<$<CONFIG:RelWithDebInfo>:/arch:AVX2>
        )
    endif()

else()
    # --- GCC/Clang (Linux/macOS) ---
    # Release: maximum speed (good for Raspberry Pi too)
    set(RELEASE_FLAGS -O3 -DNDEBUG -flto)

    # CPU tuning:
    # - On ARM/AArch64 (e.g., Raspberry Pi 5 64-bit): -mcpu=native (best when building on the Pi)
    # - On x86_64: -march=native for local builds, else a portable baseline
    if(CMAKE_SYSTEM_PROCESSOR MATCHES "arm|aarch64|arm64")
        if(USE_NATIVE_ARCH)
            list(APPEND RELEASE_FLAGS -mcpu=native)
        else()
            # Raspberry Pi 5 CPU (useful if cross-compiling)
            list(APPEND RELEASE_FLAGS -mcpu=cortex-a76)
        endif()
         # Fix AArch64 TLS relocation overflow with thread_local + LTO
        list(APPEND RELEASE_FLAGS -mtls-size=32)
    else()
        if(USE_NATIVE_ARCH)
            list(APPEND RELEASE_FLAGS -march=native)
        else()
            # Reasonably portable modern x86-64 baseline (GCC/Clang)
            list(APPEND RELEASE_FLAGS -march=x86-64-v3)
        endif()
    endif()

    # Profile-guided optimization, driven by the makefile: build with GENERATE, run bench
    # (writes the .gcda profile next to the object files), then build again with USE.
    if(CMAKE_CXX_COMPILER_ID STREQUAL "GNU")
        if(PGO STREQUAL "GENERATE")
            list(APPEND RELEASE_FLAGS -fprofile-generate -fprofile-update=atomic)
            target_link_options(Chess-Bot_Engine PRIVATE -fprofile-generate)
        elseif(PGO STREQUAL "USE")
            list(APPEND RELEASE_FLAGS -fprofile-use -fprofile-partial-training -Wno-missing-profile)
        endif()
    endif()

    target_compile_options(Chess-Bot_Engine PRIVATE
        $<$<CONFIG:Release>:${RELEASE_FLAGS}>
    )
    target_link_options(Chess-Bot_Engine PRIVATE
        $<$<CONFIG:Release>:-flto>
    )
endif()

# Enable LTO (CMake's built-in way) for Release
set_target_properties(Chess-Bot_Engine PROPERTIES
    INTERPROCEDURAL_OPTIMIZATION_RELEASE TRUE
)

install(TARGETS Chess-Bot_Engine RUNTIME DESTINATION bin)
