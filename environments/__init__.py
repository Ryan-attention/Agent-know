#!/usr/bin/env python
# -*- coding: utf-8 -*-

from typing import Dict, List, Optional, Tuple
from agent_core import (
    ActionSpace,
    Agent,
    Environment,
    Perception,
    State,
    StochasticEnvironment,
    TransitionResult,
)


class DosCuartosEnvironment(Environment):
    ROOM_A = "A"
    ROOM_B = "B"
    CLEAN = "limpio"
    DIRTY = "sucio"

    VALID_POSITIONS = (ROOM_A, ROOM_B)
    VALID_STATES = (CLEAN, DIRTY)

    def __init__(
        self,
        robot_start: str = ROOM_A,
        room_a_state: str = DIRTY,
        room_b_state: str = DIRTY
    ):
        state = State(
            robot_position=robot_start,
            room_states=(room_a_state, room_b_state)
        )
        super().__init__(state)
        self._position_map = {self.ROOM_A: 0, self.ROOM_B: 1}

    def _get_current_room_index(self) -> int:
        return self._position_map[self._state.robot_position]

    def execute_action(self, action: str) -> TransitionResult:
        current_idx = self._get_current_room_index()
        rooms = list(self._state.room_states)
        cost = self.get_cost(action)
        success = True

        if action == ActionSpace.CLEAN:
            rooms[current_idx] = self.CLEAN
        elif action == ActionSpace.NAVIGATE_LEFT:
            new_pos = self.ROOM_A
            new_state = State(robot_position=new_pos, room_states=tuple(rooms))
            self._state = new_state
            return TransitionResult(new_state=new_state, local_cost=cost, success=success)
        elif action == ActionSpace.NAVIGATE_RIGHT:
            new_pos = self.ROOM_B
            new_state = State(robot_position=new_pos, room_states=tuple(rooms))
            self._state = new_state
            return TransitionResult(new_state=new_state, local_cost=cost, success=success)
        elif action == ActionSpace.IDLE:
            pass
        else:
            success = False

        new_state = State(
            robot_position=self._state.robot_position,
            room_states=tuple(rooms)
        )
        self._state = new_state
        return TransitionResult(new_state=new_state, local_cost=cost, success=success)

    def perceive(self) -> Perception:
        idx = self._get_current_room_index()
        return Perception(
            location=self._state.robot_position,
            cleanliness=self._state.room_states[idx]
        )

    def is_done(self) -> bool:
        return all(s == self.CLEAN for s in self._state.room_states)

    def get_dirty_rooms(self) -> List[int]:
        return [i for i, s in enumerate(self._state.room_states) if s == self.DIRTY]


class DosCuartosStochastic(DosCuartosEnvironment):
    def __init__(
        self,
        robot_start: str = "A",
        room_a_state: str = "sucio",
        room_b_state: str = "sucio",
        clean_success_rate: float = 0.8,
        move_success_rate: float = 0.8,
        stay_rate: float = 0.1
    ):
        super().__init__(robot_start, room_a_state, room_b_state)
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
                return random.choice([ActionSpace.NAVIGATE_LEFT, ActionSpace.NAVIGATE_RIGHT])
        return intended_action

    def execute_action(self, action: str) -> TransitionResult:
        actual_action = self._apply_stochastic_outcome(action)
        return DosCuartosEnvironment.execute_action(self, actual_action)


class RoomLocation:
    FLOOR_1 = 0
    FLOOR_2 = 1
    FLOOR_3 = 2
    LEFT = 0
    CENTER = 1
    RIGHT = 2

    @staticmethod
    def get_position(floor: int, column: int) -> str:
        return f"F{floor}C{column}"

    @staticmethod
    def get_floor(position: str) -> int:
        return int(position[1])

    @staticmethod
    def get_column(position: str) -> int:
        return int(position[3])

    @staticmethod
    def is_right_side(position: str) -> bool:
        return RoomLocation.get_column(position) == RoomLocation.RIGHT

    @staticmethod
    def is_left_side(position: str) -> bool:
        return RoomLocation.get_column(position) == RoomLocation.LEFT

    @staticmethod
    def is_on_floor(position: str, floor: int) -> bool:
        return RoomLocation.get_floor(position) == floor

    @staticmethod
    def can_move_up(position: str) -> bool:
        return (
            RoomLocation.is_right_side(position) and
            RoomLocation.get_floor(position) < RoomLocation.FLOOR_3
        )

    @staticmethod
    def can_move_down(position: str) -> bool:
        return (
            RoomLocation.is_left_side(position) and
            RoomLocation.get_floor(position) > RoomLocation.FLOOR_1 + 1
        )


class NueveCuartosEnvironment(Environment):
    TOTAL_ROOMS = 9
    CLEAN = "limpio"
    DIRTY = "sucio"

    ROOM_NAMES = [
        RoomLocation.get_position(1, 0),
        RoomLocation.get_position(1, 1),
        RoomLocation.get_position(1, 2),
        RoomLocation.get_position(2, 0),
        RoomLocation.get_position(2, 1),
        RoomLocation.get_position(2, 2),
        RoomLocation.get_position(3, 0),
        RoomLocation.get_position(3, 1),
        RoomLocation.get_position(3, 2),
    ]

    def __init__(
        self,
        initial_state: Optional[State] = None,
        robot_start: Optional[str] = None,
        custom_room_states: Optional[Tuple[str, ...]] = None
    ):
        if initial_state:
            state = initial_state
        else:
            robot_pos = robot_start or self.ROOM_NAMES[0]
            room_states = custom_room_states or (self.DIRTY,) * self.TOTAL_ROOMS
            state = State(robot_position=robot_pos, room_states=room_states)

        cost_table = {
            ActionSpace.NAVIGATE_LEFT: 1,
            ActionSpace.NAVIGATE_RIGHT: 1,
            ActionSpace.MOVE_UP: 3,
            ActionSpace.MOVE_DOWN: 3,
            ActionSpace.CLEAN: 1,
            ActionSpace.IDLE: 0,
        }
        super().__init__(state, cost_table)
        self._position_index = {name: i for i, name in enumerate(self.ROOM_NAMES)}

    def _get_room_index(self, position: str) -> int:
        return self._position_index[position]

    def _get_current_index(self) -> int:
        return self._position_index[self._state.robot_position]

    def execute_action(self, action: str) -> TransitionResult:
        current_pos = self._state.robot_position
        rooms = list(self._state.room_states)
        cost = self.get_cost(action)
        success = True

        if action == ActionSpace.CLEAN:
            idx = self._get_current_index()
            rooms[idx] = self.CLEAN
        elif action == ActionSpace.NAVIGATE_RIGHT:
            col = RoomLocation.get_column(current_pos)
            if col < RoomLocation.RIGHT:
                new_pos = RoomLocation.get_position(
                    RoomLocation.get_floor(current_pos),
                    col + 1
                )
                self._state = State(robot_position=new_pos, room_states=tuple(rooms))
                return TransitionResult(new_state=self._state, local_cost=cost, success=True)
        elif action == ActionSpace.NAVIGATE_LEFT:
            col = RoomLocation.get_column(current_pos)
            if col > RoomLocation.LEFT:
                new_pos = RoomLocation.get_position(
                    RoomLocation.get_floor(current_pos),
                    col - 1
                )
                self._state = State(robot_position=new_pos, room_states=tuple(rooms))
                return TransitionResult(new_state=self._state, local_cost=cost, success=True)
        elif action == ActionSpace.MOVE_UP:
            if RoomLocation.can_move_up(current_pos):
                new_pos = RoomLocation.get_position(
                    RoomLocation.get_floor(current_pos) + 1,
                    RoomLocation.get_column(current_pos)
                )
                self._state = State(robot_position=new_pos, room_states=tuple(rooms))
                return TransitionResult(new_state=self._state, local_cost=cost, success=True)
            else:
                success = False
        elif action == ActionSpace.MOVE_DOWN:
            if RoomLocation.can_move_down(current_pos):
                new_pos = RoomLocation.get_position(
                    RoomLocation.get_floor(current_pos) - 1,
                    RoomLocation.get_column(current_pos)
                )
                self._state = State(robot_position=new_pos, room_states=tuple(rooms))
                return TransitionResult(new_state=self._state, local_cost=cost, success=True)
            else:
                success = False
        elif action == ActionSpace.IDLE:
            pass
        else:
            success = False

        new_state = State(
            robot_position=self._state.robot_position,
            room_states=tuple(rooms)
        )
        self._state = new_state
        return TransitionResult(new_state=new_state, local_cost=cost, success=success)

    def perceive(self) -> Perception:
        idx = self._get_current_index()
        return Perception(
            location=self._state.robot_position,
            cleanliness=self._state.room_states[idx]
        )

    def is_done(self) -> bool:
        return all(s == self.CLEAN for s in self._state.room_states)

    def get_dirty_rooms(self) -> List[int]:
        return [i for i, s in enumerate(self._state.room_states) if s == self.DIRTY]

    def reset_to_state(self, state: State) -> None:
        self._state = state


class NueveCuartosCiego(NueveCuartosEnvironment):
    def perceive(self) -> Perception:
        return Perception(location=self._state.robot_position, cleanliness="desconocido")


class NueveCuartosStochastic(NueveCuartosEnvironment):
    def __init__(
        self,
        initial_state: Optional[State] = None,
        robot_start: Optional[str] = None,
        clean_success_rate: float = 0.8,
        move_success_rate: float = 0.8,
        stay_rate: float = 0.1
    ):
        if initial_state:
            state = initial_state
        else:
            robot_pos = robot_start or self.ROOM_NAMES[0]
            state = State(robot_position=robot_pos, room_states=(self.DIRTY,) * 9)

        Environment.__init__(self, state)
        StochasticEnvironment.__init__(
            self,
            state,
            clean_success_rate=clean_success_rate,
            move_success_rate=move_success_rate,
            stay_rate=stay_rate
        )
        self._position_index = {name: i for i, name in enumerate(self.ROOM_NAMES)}

    def execute_action(self, action: str) -> TransitionResult:
        actual_action = self._apply_stochastic_outcome(action)
        return NueveCuartosEnvironment.execute_action(self, actual_action)
