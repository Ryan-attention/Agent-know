#!/usr/bin/env python3
import sys
sys.path.insert(0, '/Users/admin/Developer/1-Agentes-Inteligentes-master')

from typing import List
from agent_core import ActionSpace
from environments import (
    DosCuartosEnvironment,
    DosCuartosStochastic,
    NueveCuartosCiego,
    NueveCuartosEnvironment,
    NueveCuartosStochastic,
)
from agents import (
    BlindNineRoomAgent,
    BlindTwoRoomAgent,
    ModelBasedNineRoomAgent,
    ModelBasedTwoRoomAgent,
    RandomAgent,
    ReactiveNineRoomAgent,
    ReactiveTwoRoomAgent,
)
from simulator import SimulationEngine, SimulationResult, SimulationVisualizer


class InteractiveSimulator:
    @staticmethod
    def run_two_rooms_demo() -> None:
        SimulationVisualizer.print_header("DEMO: DOS CUARTOS")

        scenarios = [
            ("DosCuartosEnvironment", DosCuartosEnvironment, [
                ReactiveTwoRoomAgent,
                ModelBasedTwoRoomAgent,
            ]),
        ]

        for env_name, env_class, agent_classes in scenarios:
            env = env_class()
            print(f"\n{env_name} con agentes:")

            results: List[SimulationResult] = []
            for agent_class in agent_classes:
                agent = agent_class()
                engine = SimulationEngine(env, agent, max_steps=100, verbose=False)
                result = engine.run_full_simulation()
                results.append(result)
                env = env_class()

            SimulationVisualizer.print_comparison_table(results)

    @staticmethod
    def run_nine_rooms_demo() -> None:
        SimulationVisualizer.print_header("DEMO: NUEVE CUARTOS")

        env = NueveCuartosEnvironment()
        agent_classes = [
            ReactiveNineRoomAgent,
            ModelBasedNineRoomAgent,
        ]

        results: List[SimulationResult] = []
        for agent_class in agent_classes:
            env = NueveCuartosEnvironment()
            agent = agent_class()
            engine = SimulationEngine(env, agent, max_steps=200, verbose=False)
            result = engine.run_full_simulation()
            results.append(result)

        SimulationVisualizer.print_comparison_table(results)

    @staticmethod
    def run_blind_nine_rooms_demo() -> None:
        SimulationVisualizer.print_header("DEMO: NUEVE CUARTOS CIEGO")

        agent_classes = [
            BlindNineRoomAgent,
            RandomAgent,
        ]

        results: List[SimulationResult] = []
        for agent_class in agent_classes:
            env = NueveCuartosCiego()
            agent = agent_class(ActionSpace.ALL_ACTIONS)
            engine = SimulationEngine(env, agent, max_steps=300, verbose=False)
            result = engine.run_full_simulation()
            results.append(result)

        SimulationVisualizer.print_comparison_table(results)


if __name__ == "__main__":
    # Only run blind demo
    InteractiveSimulator.run_blind_nine_rooms_demo()
