"""Generate, tune, analyze, and validate the Hardline math package."""

import argparse

from gamestate import GameState
from game_config import GameConfig
from game_optimization import OptimizationSetup
from optimization_program.run_script import OptimizationExecution
from utils.game_analytics.run_analysis import create_stat_sheet
from utils.rgs_verification import execute_all_tests
from src.state.run_sims import create_books
from src.write_data.write_configs import generate_configs

PROFILES = {
    "smoke": 10_000,
    "dev": 100_000,
    "tuning": 1_000_000,
    "final": 10_000_000,
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", choices=PROFILES, default="smoke")
    parser.add_argument("--threads", type=int, default=10)
    parser.add_argument("--rust-threads", type=int, default=20)
    parser.add_argument("--batch-size", type=int, default=10_000)
    parser.add_argument("--skip-optimizer", action="store_true")
    parser.add_argument("--skip-analysis", action="store_true")
    parser.add_argument("--skip-format-checks", action="store_true")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    num_threads = args.threads
    rust_threads = args.rust_threads
    batching_size = args.batch_size
    compression = True
    profiling = False

    spins = PROFILES[args.profile]
    num_sim_args = {"base": spins, "bonus": spins}

    run_conditions = {
        "run_sims": True,
        "run_optimization": not args.skip_optimizer,
        "run_analysis": not args.skip_analysis,
        "run_format_checks": not args.skip_format_checks,
    }
    target_modes = ["base", "bonus"]

    config = GameConfig()
    gamestate = GameState(config)
    if run_conditions["run_optimization"] or run_conditions["run_analysis"]:
        optimization_setup_class = OptimizationSetup(config)

    if run_conditions["run_sims"]:
        create_books(
            gamestate,
            config,
            num_sim_args,
            batching_size,
            num_threads,
            compression,
            profiling,
        )

    generate_configs(gamestate)

    if run_conditions["run_optimization"]:
        OptimizationExecution().run_all_modes(config, target_modes, rust_threads)
        generate_configs(gamestate)

    if run_conditions["run_analysis"]:
        custom_keys = [{"symbol": "scatter"}]
        create_stat_sheet(gamestate, custom_keys=custom_keys)

    if run_conditions["run_format_checks"]:
        execute_all_tests(config)
