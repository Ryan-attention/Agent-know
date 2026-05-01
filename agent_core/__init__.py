#!/usr/bin/env python
# -*- coding: utf-8 -*-

from dataclasses import dataclass
from typing import Any, Callable, List, Optional, Tuple, Dict
from enum import Enum, auto
import random


class ActionCost(Enum):
    MOVE_HORIZONTAL = 1
    MOVE_VERTICAL = 3
    CLEAN = 1
    IDLE = 0


@dataclass(frozen=True)
class State:
    robot_position: str
    room_states: Tuple[str, ...]

    def __str__(self) -> str:
        return f"State({self.robot_position}, {self.room_states})"


@dataclass(frozen=True)
class Perception:
    location: str
    cleanliness: str


@dataclass(frozen=True)
class TransitionResult:
    new_state: State
    local_cost: int
    success: bool


class ActionSpace:
    NAVIGATE_LEFT = "ir_Izquierda"
    NAVIGATE_RIGHT = "ir_Derecha"
    MOVE_UP = "subir"
    MOVE_DOWN = "bajar"
    CLEAN = "limpiar"
    IDLE = "nada"

    ALL_ACTIONS = (NAVIGATE_LEFT, NAVIGATE_RIGHT, MOVE_UP, MOVE_DOWN, CLEAN, IDLE)

    @classmethod
    def is_vertical_move(cls, action: str) -> bool:
        return action in (cls.MOVE_UP, cls.MOVE_DOWN)

    @classmethod
    def is_horizontal_move(cls, action: str) -> bool:
        return action in (cls.NAVIGATE_LEFT, cls.NAVIGATE_RIGHT)


class Environment:
    def __init__(
        self,
        initial_state: State,
        action_cost_table: Optional[Dict[str, int]] = None
    ):
        self._state = initial_state
        self._action_costs = action_cost_table or {
            ActionSpace.NAVIGATE_LEFT: ActionCost.MOVE_HORIZONTAL.value,
            ActionSpace.NAVIGATE_RIGHT: ActionCost.MOVE_HORIZONTAL.value,
            ActionSpace.MOVE_UP: ActionCost.MOVE_VERTICAL.value,
            ActionSpace.MOVE_DOWN: ActionCost.MOVE_VERTICAL.value,
            ActionSpace.CLEAN: ActionCost.CLEAN.value,
            ActionSpace.IDLE: ActionCost.IDLE.value,
        }

    @property
    def state(self) -> State:
        return self._state

    @property
    def robot_position(self) -> str:
        return self._state.robot_position

    @property
    def room_states(self) -> Tuple[str, ...]:
        return self._state.room_states

    def get_cost(self, action: str) -> int:
        return self._action_costs.get(action, 0)

    def execute_action(self, action: str) -> TransitionResult:
        raise NotImplementedError

    def perceive(self) -> Perception:
        raise NotImplementedError


class Agent:
    def __init__(self, name: str = "Agent"):
        self.name = name
        self._total_cost = 0

    @property
    def total_cost(self) -> int:
        return self._total_cost

    def reset_cost(self) -> None:
        self._total_cost = 0

    def add_cost(self, cost: int) -> None:
        self._total_cost += cost

    def select_action(self, perception: Perception) -> str:
        raise NotImplementedError


class StochasticEnvironment(Environment):
    def __init__(
        self,
        initial_state: State,
        action_cost_table: Optional[Dict[str, int]] = None,
        clean_success_rate: float = 0.8,
        move_success_rate: float = 0.8,
        stay_rate: float = 0.1
    ):
        super().__init__(initial_state, action_cost_table)
        self._clean_success_rate = clean_success_rate
        self._move_success_rate = move_success_rate
        self._stay_rate = stay_rate

    def _apply_stochastic_outcome(self, intended_action: str) -> str:
        if intended_action == ActionSpace.CLEAN:
            if random.random() > self._clean_success_rate:
                return ActionSpace.IDLE
            return intended_action

        if ActionSpace.is_horizontal_move(intended_action):
            roll = random.random()
            if roll < self._move_success_rate:
                return intended_action
            elif roll < self._move_success_rate + self._stay_rate:
                return ActionSpace.IDLE
            else:
                legal = [a for a in ActionSpace.ALL_ACTIONS
                        if a not in (ActionSpace.MOVE_UP, ActionSpace.MOVE_DOWN)]
                return random.choice(legal)

        if ActionSpace.is_vertical_move(intended_action):
            roll = random.random()
            if roll < self._move_success_rate:
                return intended_action
            elif roll < self._move_success_rate + self._stay_rate:
                return ActionSpace.IDLE
            else:
                return random.choice([
                    ActionSpace.NAVIGATE_LEFT,
                    ActionSpace.NAVIGATE_RIGHT
                ])

        return intended_action
