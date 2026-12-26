#include <chrono>
#include <iostream>
#include <vector>
#include "position.h"

#include "Squares.h"
#include "benchmark.h"
#include "Default_positions.h"
#include "evaluation.h"
#include "see.h"
#include "uci.h"
#include "zobrist.h"
#include "attack_rays.h"
#include "bitboard_masks.h"
#include "MoveGenerator.h"
#include "notation_utils.h"
#include "rook_tables.h"
#include "bishop_tables.h"

void print_2d_array(const std::string& name, const std::vector<std::vector<uint64_t>>& arr) {
    if (arr.empty() || arr[0].empty())
    {
        std::cout << "const uint64_t " << name << "[0][0] = {};" << std::endl;
        return;
    }
    size_t rows = arr.size();
    size_t cols = arr[0].size();

    std::cout << "const uint64_t " << name << "[" << rows << "][" << cols << "] = {" << std::endl;
    for (size_t i = 0; i < rows; ++i)
    {
        std::cout << "    { ";
        for (size_t j = 0; j < cols; ++j)
        {
            std::cout << "0x" << std::hex << arr[i][j] << "ULL," << (j % 8 == 7 ? "\n      " : " ");
        }
        std::cout << "}," << std::endl;
    }
    std::cout << "};" << std::endl << std::endl;
}

int main(int argc, char* argv[]) {
    Zobrist::initialize_keys();

    if (argc >= 2 && std::string(argv[1]) == "bench") {
        return run_benchmark(get_defaults("bench"));
    }
    if (argc >= 2 && std::string(argv[1]) == "bench_full") {
        return run_benchmark(get_defaults("full_bench"));
    }
    if (argc >= 2 && std::string(argv[1]) == "bench_tt") {
        return run_benchmark(get_defaults("full_bench"), true);
    }
    if (argc >= 2 && std::string(argv[1]) == "bench_game") {
        return run_benchmark_game();
    }
    // Keep std::cout synchronized with stdio: the search thread prints "bestmove" while the
    // UCI thread prints "readyok", and only synchronized streams are safe across threads.
    // With sync_with_stdio(false) a "readyok" sent right after "bestmove" could get lost.
    std::cin.tie(nullptr);
    uci_loop();
    return 0;
}
