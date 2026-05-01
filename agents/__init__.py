#!/usr/bin/env python
# -*- coding: utf-8 -*-

import random
from typing import Dict, List, Optional, Tuple
from agent_core import ActionSpace, Agent, Perception, State


class RandomAgent(Agent):
    def __init__(self, actions: List[str], name: str = "RandomAgent"):
        super().__init__(name)
        self._actions = actions

    def select_action(self, perception: Perception) -> str:
        return random.choice(self._actions)


class ReactiveTwoRoomAgent(Agent):
    def __init__(self, name: str = "ReactiveTwoRoom"):
        super().__init__(name)

    def select_action(self, perception: Perception) -> str:
        robot_loc, cleanliness = perception.location, perception.cleanliness

        if cleanliness == "sucio":
            return ActionSpace.CLEAN
        elif robot_loc == "B":
            return ActionSpace.NAVIGATE_LEFT
        else:
            return ActionSpace.NAVIGATE_RIGHT


class ModelBasedTwoRoomAgent(Agent):
    def __init__(self, name: str = "ModelBasedTwoRoom"):
        super().__init__(name)
        self._model: List[str] = ["A", "sucio", "sucio"]
        self._previous_location: Optional[str] = None

    def select_action(self, perception: Perception) -> str:
        robot_loc, cleanliness = perception.location, perception.cleanliness

        if self._previous_location is not None and self._previous_location != robot_loc:
            self._model[0] = robot_loc

        self._previous_location = robot_loc
        self._model[1 if robot_loc == "A" else 2] = cleanliness

        room_a, room_b = self._model[1], self._model[2]

        if room_a == room_b == "limpio":
            return ActionSpace.IDLE
        elif cleanliness == "sucio":
            return ActionSpace.CLEAN
        elif robot_loc == "B":
            return ActionSpace.NAVIGATE_LEFT
        else:
            return ActionSpace.NAVIGATE_RIGHT

    def reset_model(self) -> None:
        self._model = ["A", "sucio", "sucio"]
        self._previous_location = None


class BlindTwoRoomAgent(Agent):
    def __init__(self, name: str = "BlindTwoRoom"):
        super().__init__(name)
        self._model: List[str] = ["?", "sucio", "sucio"]
        self._previous_location: Optional[str] = None
        self._just_cleaned: bool = False

    def select_action(self, perception: Perception) -> str:
        robot_loc = perception.location

        if self._previous_location is not None and self._previous_location != robot_loc:
            self._model[0] = robot_loc

        self._previous_location = robot_loc

        if self._model[0] == "?":
            return ActionSpace.NAVIGATE_RIGHT

        room_a, room_b = self._model[1], self._model[2]

        if room_a == room_b == "limpio":
            return ActionSpace.IDLE

        current_idx = 1 if self._model[0] == "A" else 2
        current_state = self._model[current_idx]

        if current_state == "sucio" and not self._just_cleaned:
            self._just_cleaned = True
            return ActionSpace.CLEAN

        self._just_cleaned = False

        if self._model[0] == "B":
            return ActionSpace.NAVIGATE_LEFT
        else:
            return ActionSpace.NAVIGATE_RIGHT

    def reset_model(self) -> None:
        self._model = ["?", "sucio", "sucio"]
        self._previous_location = None
        self._just_cleaned = False


class ReactiveNineRoomAgent(Agent):
    def __init__(self, name: str = "ReactiveNineRoom"):
        super().__init__(name)

    def select_action(self, perception: Perception) -> str:
        from environments import RoomLocation

        robot_loc, cleanliness = perception.location, perception.cleanliness

        if cleanliness == "sucio":
            return ActionSpace.CLEAN

        col = RoomLocation.get_column(robot_loc)
        if col < RoomLocation.RIGHT:
            return ActionSpace.NAVIGATE_RIGHT
        elif col > RoomLocation.LEFT:
            return ActionSpace.NAVIGATE_LEFT

        return ActionSpace.IDLE


class ModelBasedNineRoomAgent(Agent):
    def __init__(self, name: str = "ModelBasedNineRoom"):
        super().__init__(name)
        self._initialize_model()

    def _initialize_model(self) -> None:
        self._model: List[str] = [
            "F1C0", "sucio", "sucio", "sucio",
            "sucio", "sucio", "sucio", "sucio", "sucio"
        ]
        self._position_map: Dict[str, int] = {
            "F1C0": 1, "F1C1": 2, "F1C2": 3,
            "F2C0": 4, "F2C1": 5, "F2C2": 6,
            "F3C0": 7, "F3C1": 8, "F3C2": 9
        }
        self._previous_location: Optional[str] = None

    def select_action(self, perception: Perception) -> str:
        from environments import RoomLocation

        robot_loc, cleanliness = perception.location, perception.cleanliness

        if self._previous_location is not None and self._previous_location != robot_loc:
            self._model[0] = robot_loc

        self._previous_location = robot_loc

        self._model[0] = robot_loc
        idx = self._position_map[robot_loc]
        self._model[idx] = cleanliness

        if all(room == "limpio" for room in self._model[1:]):
            return ActionSpace.IDLE

        if cleanliness == "sucio":
            return ActionSpace.CLEAN

        col = RoomLocation.get_column(robot_loc)
        if col < RoomLocation.RIGHT:
            return ActionSpace.NAVIGATE_RIGHT
        elif col > RoomLocation.LEFT:
            return ActionSpace.NAVIGATE_LEFT

        if RoomLocation.can_move_up(robot_loc):
            return ActionSpace.MOVE_UP
        elif RoomLocation.can_move_down(robot_loc):
            return ActionSpace.MOVE_DOWN

        return ActionSpace.IDLE

    def reset_model(self) -> None:
        self._initialize_model()


class BlindNineRoomAgent(Agent):
    def __init__(self, name: str = "BlindNineRoom"):
        super().__init__(name)
        self._initialize_model()

    def _initialize_model(self) -> None:
        self._model: List[str] = [
            "F1C0", "sucio", "sucio", "sucio",
            "sucio", "sucio", "sucio", "sucio", "sucio"
        ]
        self._position_map: Dict[str, int] = {
            "F1C0": 1, "F1C1": 2, "F1C2": 3,
            "F2C0": 4, "F2C1": 5, "F2C2": 6,
            "F3C0": 7, "F3C1": 8, "F3C2": 9
        }
        self._previous_location: Optional[str] = None
        self._just_cleaned: bool = False

    def _find_next_dirty_room(self) -> Optional[str]:
        for idx in range(1, 10):
            if self._model[idx] == "sucio":
                for pos, i in self._position_map.items():
                    if i == idx:
                        return pos
        return None

    def _get_direction_to_target(self, current: str, target: str) -> str:
        from environments import RoomLocation

        current_floor = RoomLocation.get_floor(current)
        target_floor = RoomLocation.get_floor(target)
        current_col = RoomLocation.get_column(current)
        target_col = RoomLocation.get_column(target)

        if target_floor > current_floor and RoomLocation.can_move_up(current):
            return ActionSpace.MOVE_UP
        elif target_floor < current_floor and RoomLocation.can_move_down(current):
            return ActionSpace.MOVE_DOWN

        if target_col > current_col:
            return ActionSpace.NAVIGATE_RIGHT
        elif target_col < current_col:
            return ActionSpace.NAVIGATE_LEFT

        return ActionSpace.IDLE

    def select_action(self, perception: Perception) -> str:
        from environments import RoomLocation

        robot_loc = perception.location

        if self._previous_location is not None and self._previous_location != robot_loc:
            self._model[0] = robot_loc

        self._previous_location = robot_loc

        if all(room == "limpio" for room in self._model[1:]):
            return ActionSpace.IDLE

        target = self._find_next_dirty_room()
        if target is None:
            return ActionSpace.IDLE

        current_idx = self._position_map.get(robot_loc, 1)
        current_state = self._model[current_idx]

        if current_state == "sucio" and not self._just_cleaned:
            self._just_cleaned = True
            return ActionSpace.CLEAN

        self._just_cleaned = False

        if robot_loc != target:
            return self._get_direction_to_target(robot_loc, target)

        return ActionSpace.IDLE

    def reset_model(self) -> None:
        self._initialize_model()
