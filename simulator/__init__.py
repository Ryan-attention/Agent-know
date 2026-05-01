#!/usr/bin/env python
# -*- coding: utf-8 -*-

from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Tuple
import time

from agent_core import ActionSpace, Agent, Environment, Perception, State
from agents import (
    BlindNineRoomAgent,
    BlindTwoRoomAgent,
    ModelBasedNineRoomAgent,
    ModelBasedTwoRoomAgent,
    RandomAgent,
    ReactiveNineRoomAgent,
    ReactiveTwoRoomAgent,
)


@dataclass
class SimulationStep:
    step_number: int
    action: Optional[str]
    state: State
    perception: Perception
    cost: int
    total_cost: int
    success: bool


@dataclass
class SimulationResult:
    environment_type: str
    agent_type: str
    initial_state: State
    final_state: State
    steps: List[SimulationStep]
    total_cost: int
    completed: bool
    dirty_rooms_remaining: int


class SimulationEngine:
    def __init__(
        self,
        environment: Environment,
        agent: Agent,
        max_steps: int = 100,
        verbose: bool = True
    ):
        self._env = environment
        self._agent = agent
        self._max_steps = max_steps
        self._verbose = verbose
        self._steps: List[SimulationStep] = []
        self._total_cost = 0
        self._current_step = 0

    @property
    def steps(self) -> List[SimulationStep]:
        return self._steps

    @property
    def total_cost(self) -> int:
        return self._total_cost

    @property
    def current_step(self) -> int:
        return self._current_step

    def reset(self, new_environment: Optional[Environment] = None) -> None:
        if new_environment:
            self._env = new_environment
        self._steps = []
        self._total_cost = 0
        self._current_step = 0
        self._agent.reset_cost()

    def run_step(self) -> bool:
        if self._current_step >= self._max_steps:
            return False

        perception = self._env.perceive()
        action = self._agent.select_action(perception)

        result = self._env.execute_action(action)
        self._total_cost += result.local_cost
        self._agent.add_cost(result.local_cost)

        step = SimulationStep(
            step_number=self._current_step,
            action=action,
            state=self._env.state,
            perception=perception,
            cost=result.local_cost,
            total_cost=self._total_cost,
            success=result.success
        )
        self._steps.append(step)
        self._current_step += 1

        return self._current_step < self._max_steps

    def run_full_simulation(self) -> SimulationResult:
        while self.run_step():
            pass

        return self._get_result()

    def _get_result(self) -> SimulationResult:
        env_name = type(self._env).__name__
        agent_name = type(self._agent).__name__

        final_perception = self._env.perceive()
        dirty_count = 0
        if hasattr(self._env, 'get_dirty_rooms'):
            dirty_count = len(self._env.get_dirty_rooms())

        return SimulationResult(
            environment_type=env_name,
            agent_type=agent_name,
            initial_state=self._steps[0].state if self._steps else self._env.state,
            final_state=self._env.state,
            steps=self._steps,
            total_cost=self._total_cost,
            completed=dirty_count == 0,
            dirty_rooms_remaining=dirty_count
        )


class SimulationVisualizer:
    ANSI_COLORS = {
        'reset': '\033[0m',
        'red': '\033[91m',
        'green': '\033[92m',
        'yellow': '\033[93m',
        'blue': '\033[94m',
        'magenta': '\033[95m',
        'cyan': '\033[96m',
        'white': '\033[97m',
        'bold': '\033[1m',
    }

    @classmethod
    def clear_screen(cls) -> None:
        print('\033[2J\033[H', end='')

    @classmethod
    def print_header(cls, title: str) -> None:
        width = 70
        print(cls.ANSI_COLORS['bold'] + cls.ANSI_COLORS['cyan'])
        print('=' * width)
        print(f"{title:^70}")
        print('=' * width)
        print(cls.ANSI_COLORS['reset'])

    @classmethod
    def print_simulation_step(cls, step: SimulationStep, env_name: str) -> None:
        color = cls.ANSI_COLORS['green'] if step.success else cls.ANSI_COLORS['red']

        print(f"\n{cls.ANSI_COLORS['bold']}Paso {step.step_number}{cls.ANSI_COLORS['reset']}")
        print(f"  Acción: {color}{step.action or 'N/A'}{cls.ANSI_COLORS['reset']}")
        print(f"  Ubicación robot: {cls.ANSI_COLORS['yellow']}{step.perception.location}{cls.ANSI_COLORS['reset']}")
        print(f"  Estado habitación: {step.perception.cleanness}")
        print(f"  Costo local: {step.cost}")
        print(f"  Costo total: {cls.ANSI_COLORS['magenta']}{step.total_cost}{cls.ANSI_COLORS['reset']}")

    @classmethod
    def print_simulation_result(cls, result: SimulationResult) -> None:
        cls.print_header("RESULTADO DE SIMULACIÓN")

        status_color = cls.ANSI_COLORS['green'] if result.completed else cls.ANSI_COLORS['yellow']
        status_text = "COMPLETADO" if result.completed else "INCOMPLETO"

        print(f"\n{cls.ANSI_COLORS['bold']}Entorno:{cls.ANSI_COLORS['reset']} {result.environment_type}")
        print(f"{cls.ANSI_COLORS['bold']}Agente:{cls.ANSI_COLORS['reset']} {result.agent_type}")
        print(f"{cls.ANSI_COLORS['bold']}Estado inicial:{cls.ANSI_COLORS['reset']} {result.initial_state}")
        print(f"{cls.ANSI_COLORS['bold']}Estado final:{cls.ANSI_COLORS['reset']} {result.final_state}")
        print(f"{cls.ANSI_COLORS['bold']}Total pasos:{cls.ANSI_COLORS['reset']} {len(result.steps)}")
        print(f"{cls.ANSI_COLORS['bold']}Costo total:{cls.ANSI_COLORS['reset']} {cls.ANSI_COLORS['magenta']}{result.total_cost}{cls.ANSI_COLORS['reset']}")
        print(f"{cls.ANSI_COLORS['bold']}Estado:{cls.ANSI_COLORS['reset']} {status_color}{status_text}{cls.ANSI_COLORS['reset']}")

        if result.dirty_rooms_remaining > 0:
            print(f"{cls.ANSI_COLORS['bold']}Habitaciones sucias restantes:{cls.ANSI_COLORS['reset']} {cls.ANSI_COLORS['red']}{result.dirty_rooms_remaining}{cls.ANSI_COLORS['reset']}")

    @classmethod
    def print_comparison_table(cls, results: List[SimulationResult]) -> None:
        cls.print_header("COMPARACIÓN DE AGENTES")

        print(f"\n{cls.ANSI_COLORS['bold']}{'Agente':<35} {'Costo Total':<15} {'Pasos':<10} {'Estado':<15}{cls.ANSI_COLORS['reset']}")
        print('-' * 75)

        for result in results:
            status = "COMPLETO" if result.completed else "INCOMPLETO"
            status_color = cls.ANSI_COLORS['green'] if result.completed else cls.ANSI_COLORS['yellow']

            print(f"{result.agent_type:<35} "
                  f"{cls.ANSI_COLORS['magenta']}{result.total_cost:<15}{cls.ANSI_COLORS['reset']} "
                  f"{len(result.steps):<10} "
                  f"{status_color}{status:<15}{cls.ANSI_COLORS['reset']}")

        print('-' * 75)


def run_comparison_simulation(
    environment_class,
    agent_classes: List[type],
    initial_state: State,
    num_steps: int = 200,
    num_trials: int = 5
) -> List[SimulationResult]:
    results = []

    for agent_class in agent_classes:
        trial_results = []

        for trial in range(num_trials):
            env = environment_class()
            agent = agent_class()

            engine = SimulationEngine(env, agent, max_steps=num_steps, verbose=False)
            result = engine.run_full_simulation()
            trial_results.append(result)

        avg_result = trial_results[0]
        avg_cost = sum(r.total_cost for r in trial_results) / num_trials
        avg_steps = sum(len(r.steps) for r in trial_results) / num_trials

        from dataclasses import replace
        best_result = min(trial_results, key=lambda x: x.total_cost)
        results.append(replace(
            best_result,
            total_cost=int(avg_cost)
        ))

    return results
