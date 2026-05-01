#!/usr/bin/env python
# -*- coding: utf-8 -*-

from typing import List, Tuple
from agent_core import ActionSpace, Perception, State
from agent_core import Agent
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

    @staticmethod
    def run_stochastic_demo() -> None:
        SimulationVisualizer.print_header("DEMO: ENTORNO ESTOCÁSTICO")

        scenarios = [
            ("DosCuartos Estocástico", DosCuartosStochastic),
            ("NueveCuartos Estocástico", NueveCuartosStochastic),
        ]

        for env_name, env_class in scenarios:
            env = env_class()
            agent = ModelBasedTwoRoomAgent() if "Dos" in env_name else ModelBasedNineRoomAgent()

            engine = SimulationEngine(env, agent, max_steps=200, verbose=False)
            result = engine.run_full_simulation()

            print(f"\n{env_name} con agente {type(agent).__name__}:")
            SimulationVisualizer.print_simulation_result(result)

    @staticmethod
    def run_comparison_200_steps() -> None:
        SimulationVisualizer.print_header("COMPARACIÓN: 200 PASOS")

        print("\nComparando agentes en NueveCuartos...")

        agent_classes = [
            RandomAgent,
            ReactiveNineRoomAgent,
            ModelBasedNineRoomAgent,
            BlindNineRoomAgent,
        ]

        results: List[SimulationResult] = []
        for agent_class in agent_classes:
            env = NueveCuartosEnvironment()
            actions = ActionSpace.ALL_ACTIONS
            agent = agent_class() if agent_class in [ReactiveNineRoomAgent, ModelBasedNineRoomAgent, BlindNineRoomAgent] else agent_class(actions)
            engine = SimulationEngine(env, agent, max_steps=200, verbose=False)
            result = engine.run_full_simulation()
            results.append(result)

        SimulationVisualizer.print_comparison_table(results)


def run_all_tests() -> None:
    print("\n" + "=" * 70)
    print("EJECUTANDO SUITES DE PRUEBA")
    print("=" * 70)

    test_dos_cuartos()
    test_nueve_cuartos()
    test_blind_environment()
    test_stochastic_environment()

    print("\n" + "=" * 70)
    print("TODAS LAS PRUEBAS COMPLETADAS")
    print("=" * 70)


def test_dos_cuartos() -> None:
    print("\n[TEST] DosCuartosEnvironment")

    env = DosCuartosEnvironment()
    assert env.robot_position == "A"
    assert env.room_states == ("sucio", "sucio")

    result = env.execute_action(ActionSpace.CLEAN)
    assert result.success
    assert env.room_states[0] == "limpio"

    result = env.execute_action(ActionSpace.NAVIGATE_RIGHT)
    assert result.success
    assert env.robot_position == "B"

    perception = env.perceive()
    assert perception.location == "B"

    print("  [PASS] DosCuartosEnvironment")


def test_nueve_cuartos() -> None:
    print("\n[TEST] NueveCuartosEnvironment")

    env = NueveCuartosEnvironment()
    assert env.robot_position == "F1C0"
    assert len(env.room_states) == 9
    assert all(s == "sucio" for s in env.room_states)

    env.execute_action(ActionSpace.CLEAN)
    assert env.room_states[0] == "limpio"

    env.execute_action(ActionSpace.NAVIGATE_RIGHT)
    assert env.robot_position == "F1C1"

    env.execute_action(ActionSpace.MOVE_UP)
    assert env.robot_position == "F2C1"

    env.execute_action(ActionSpace.MOVE_DOWN)
    assert env.robot_position == "F1C1"

    print("  [PASS] NueveCuartosEnvironment")


def test_blind_environment() -> None:
    print("\n[TEST] Blind Environments")

    env = DosCuartosEnvironment()
    blind_agent = BlindTwoRoomAgent()

    for _ in range(50):
        perception = env.perceive()
        action = blind_agent.select_action(perception)

        if hasattr(blind_agent, 'update_after_action'):
            blind_agent.update_after_action(action, perception)

        env.execute_action(action)

    print("  [PASS] Blind environments functional")


def test_stochastic_environment() -> None:
    print("\n[TEST] Stochastic Environments")

    for _ in range(10):
        env = DosCuartosStochastic()
        agent = ModelBasedTwoRoomAgent()

        for _ in range(100):
            perception = env.perceive()
            action = agent.select_action(perception)
            env.execute_action(action)

    print("  [PASS] Stochastic environments functional")


def main() -> None:
    print("\n")
    print("=" * 70)
    print("SMART AGENTS FRAMEWORK - INTELLIGENT AGENTS SIMULATION SYSTEM")
    print("=" * 70)

    InteractiveSimulator.run_two_rooms_demo()

    InteractiveSimulator.run_nine_rooms_demo()

    InteractiveSimulator.run_blind_nine_rooms_demo()

    InteractiveSimulator.run_stochastic_demo()

    run_all_tests()


if __name__ == "__main__":
    main()
