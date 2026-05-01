#!/usr/bin/env python3
import sys
sys.path.insert(0, '/Users/admin/Developer/1-Agentes-Inteligentes-master')

from environments import NueveCuartosCiego
from agents import BlindNineRoomAgent
from simulator import SimulationEngine
from agent_core import ActionSpace

def run_test():
    print("Creating environment and agent...")
    env = NueveCuartosCiego()
    agent = BlindNineRoomAgent(ActionSpace.ALL_ACTIONS)

    print(f"Environment type: {type(env)}")
    print(f"Agent type: {type(agent)}")
    print(f"Agent name: {agent.name}")
    print(f"Initial position: {env.robot_position}")

    print("\nCreating engine...")
    engine = SimulationEngine(env, agent, max_steps=300, verbose=False)

    print("Running simulation...")
    try:
        result = engine.run_full_simulation()
        print(f"Simulation completed. Total cost: {result.total_cost}")
    except Exception as e:
        print(f"Error during simulation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    run_test()
