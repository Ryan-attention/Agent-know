# SentinelMind
### 智能代理（Agent）模拟框架 | Intelligent Agents Simulation Framework

```
        ╔═══════════════════════════════════════════════════════════╗
        ║     ███████╗██╗   ██╗███████╗████████╗███████╗███╗   ███╗ ║
        ║     ██╔════╝╚██╗ ██╔╝██╔════╝╚══██╔══╝██╔════╝████╗ ████║
        ║     ███████╗ ╚████╔╝ ███████╗   ██║   █████╗  ██╔████╔██║
        ║     ╚════██║  ╚██╔╝  ╚════██║   ██║   ██╔══╝  ██║╚██╔╝██║
        ║     ███████║   ██║   ███████║   ██║   ███████╗██║ ╚═╝ ██║
        ║     ╚══════╝   ╚═╝   ╚══════╝   ╚═╝   ╚══════╝╚═╝     ╚═╝
        ║              ███╗   ███╗ ██████╗ ██████╗  ██████╗ ██╗     ║
        ║              ████╗ ████║██╔═══██╗██╔══██╗██╔═══██╗██║     ║
        ║              ██╔████╔██║██║   ██║██████╔╝██║   ██║██║     ║
        ║              ██║╚██╔╝██║██║   ██║██╔══██╗██║   ██║██║     ║
        ║              ██║ ╚═╝ ██║╚██████╔╝██║  ██║╚██████╔╝███████╗ ║
        ║              ╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚══════╝ ║
        ╚═══════════════════════════════════════════════════════════╝
```

---

## 📖 项目描述 | Project Description

**SentinelMind** 是一个智能代理（Agent）模拟框架，用于研究和比较不同类型代理在各种环境中的行为和性能。

The **SentinelMind** framework is designed for simulating and comparing different types of intelligent agents across various environments. It provides a comprehensive platform for studying agent behaviors, from simple reactive agents to complex model-based reasoning systems.

### 🎯 核心特性 | Core Features

| Feature | Description |
|---------|-------------|
| 🔧 **多环境支持** | 支持双室、九室及随机环境 |
| 🤖 **多种代理类型** | 反应式、基于模型、盲代理、随机代理 |
| 📊 **性能评估** | 内置仿真引擎和可视化比较 |
| 🎲 **随机环境** | 支持概率性动作结果 |
| 🏗️ **模块化架构** | 易于扩展新代理和环境 |

---

## 🏛️ 架构 | Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                      SIMULATION ENGINE                           │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│   ┌──────────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐  │
│   │  Agent   │───▶│Perception│───▶│  Select  │───▶│  Action  │  │
│   │          │    │          │    │  Action  │    │          │  │
│   └──────────┘    └──────────┘    └──────────┘    └────┬─────┘  │
│        ▲                                                │        │
│        │                                                ▼        │
│   ┌────┴─────┐    ┌──────────┐    ┌──────────┐    ┌──────────┐  │
│   │  State   │◀───│  Update   │◀───│  Execute │◀───│Environment│  │
│   │  Model   │    │   State   │    │  Action  │    │          │  │
│   └──────────┘    └──────────┘    └──────────┘    └──────────┘  │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🌐 环境类型 | Environment Types

### 双室环境 | Two Rooms (DosCuartos)
```
┌─────────────────────┐
│   DOS CUARTOS       │
├─────────────────────┤
│                     │
│   ┌────┐  ┌────┐    │
│   │ A  │──│ B  │    │
│   │ 🧹 │  │ 🧹 │    │
│   └────┘  └────┘    │
│       🚰            │
│                     │
└─────────────────────┘
```

### 九室环境 | Nine Rooms (NueveCuartos)
```
┌─────────────────────────────┐
│      NUEVE CUARTOS         │
├─────────────────────────────┤
│                             │
│   ┌────┬────┬────┐         │
│   │F1C0│F1C1│F1C2│   ↑ F3  │
│   ├────┼────┼────┤         │
│   │F2C0│F2C1│F2C2│   ↑ F2  │
│   ├────┼────┼────┤         │
│   │F3C0│F3C1│F3C2│   ↑ F1  │
│       🚰                     │
└─────────────────────────────┘
```

---

## 🤖 代理类型 | Agent Types

| Agent Type | Description | Icon |
|------------|-------------|------|
| **Reactive** | 基于当前感知直接做出反应 | ⚡ |
| **Model-Based** | 维护环境内部模型进行规划 | 🧠 |
| **Blind** | 无法直接感知清洁度，需通过历史推断 | 👁️ |
| **Random** | 随机选择动作（基准线） | 🎲 |

### 代理架构对比 | Agent Architecture Comparison
```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   REACTIVE      │  │  MODEL-BASED    │  │     BLIND       │  │    RANDOM       │
├─────────────────┤  ├─────────────────┤  ├─────────────────┤  ├─────────────────┤
│  ┌───────────┐  │  │  ┌───────────┐  │  │  ┌───────────┐  │  │  ┌───────────┐  │
│  │ Perception│──┼──┼──│ Perception│  │  │ │ Perception│──┼──┼──│ Perception│  │
│  │    ↓     │  │  │  │    ↓      │  │  │  │    ↓      │  │  │  │    ↓      │  │
│  │ ┌─────┐  │  │  │  │ ┌──────┐ │  │  │  │ ┌──────┐ │  │  │  │ ┌──────┐ │  │
│  │ │Rule │  │  │  │  │ │Model │ │  │  │  │ │Model │ │  │  │  │ │Random│ │  │
│  │ │Table│  │  │  │  │ │Update│ │  │  │  │ │Update│ │  │  │  │ │ Select│ │  │
│  │ └──┬──┘  │  │  │  │ └──┬───┘ │  │  │  │ └──┬───┘ │  │  │  │ └──┬───┘ │  │
│  │    ↓     │  │  │  │    ↓     │  │  │  │    ↓    │  │  │  │    ↓     │  │
│  └───────────┘  │  │  └───────────┘  │  │  └───────────┘  │  │  └───────────┘  │
└─────────────────┘  └─────────────────┘  └─────────────────┘  └─────────────────┘
```

---

## 🎮 动作空间 | Action Space

```
┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐
│  LEFT   │  │  RIGHT  │  │   UP    │  │  DOWN   │  │  CLEAN  │  │  IDLE   │
│    ←    │  │    →    │  │    ↑    │  │    ↓    │  │    🧹   │  │    ⏸   │
│ir_Izqui │  │ir_Derecha│  │  subir  │  │  bajar  │  │ limpiar │  │  nada   │
└─────────┘  └─────────┘  └─────────┘  └─────────┘  └─────────┘  └─────────┘
```

| Action | Cost | Description |
|--------|------|-------------|
| `ir_Izquierda` (←) | 1 | 向左移动 |
| `ir_Derecha` (→) | 1 | 向右移动 |
| `subir` (↑) | 3 | 向上移动（仅限右侧） |
| `bajar` (↓) | 3 | 向下移动（仅限左侧） |
| `limpiar` (🧹) | 1 | 清洁当前房间 |
| `nada` (⏸) | 0 | 静止不动 |

---

## 📊 状态指示 | Status Icons

```
┌────────────────┐  ┌────────────────┐  ┌────────────────┐
│   ✅ COMPLETO  │  │ ⚠️ INCOMPLETO │  │   ❌ ERROR     │
└────────────────┘  └────────────────┘  └────────────────┘
```

---

## 🚀 快速开始 | Quick Start

### 安装 | Installation

```bash
# 克隆项目
git clone https://github.com/your-repo/SentinelMind.git
cd SentinelMind

# 运行演示
python3 main.py
```

### 基本使用 | Basic Usage

```python
from agent_core import ActionSpace
from environments import DosCuartosEnvironment, NueveCuartosEnvironment
from agents import ReactiveTwoRoomAgent, ModelBasedTwoRoomAgent
from simulator import SimulationEngine

# 创建环境
env = DosCuartosEnvironment()

# 创建代理
agent = ModelBasedTwoRoomAgent()

# 创建模拟引擎
engine = SimulationEngine(env, agent, max_steps=100)

# 运行模拟
result = engine.run_full_simulation()

print(f"Total Cost: {result.total_cost}")
```

---

## 📁 项目结构 | Project Structure

```
SentinelMind/
├── agent_core/           # 核心框架（环境、代理基类）
│   └── __init__.py
├── environments/         # 环境实现
│   └── __init__.py       # DosCuartos, NueveCuartos, Stochastic
├── agents/              # 代理实现
│   └── __init__.py      # Reactive, ModelBased, Blind, Random
├── simulator/           # 模拟引擎和可视化
│   └── __init__.py
├── assets/
│   └── icons.md         # ASCII 图标
├── main.py              # 主入口
└── README.md
```

---

## 📈 性能比较 | Performance Comparison

### 双室环境 | Two Rooms

| Agent | Total Cost | Steps | Status |
|-------|-----------|-------|--------|
| ReactiveTwoRoomAgent | 100 | 100 | ✅ COMPLETO |
| ModelBasedTwoRoomAgent | 3 | 100 | ✅ COMPLETO |

### 九室环境 | Nine Rooms

| Agent | Total Cost | Steps | Status |
|-------|-----------|-------|--------|
| ReactiveNineRoomAgent | 200 | 200 | ⚠️ INCOMPLETO |
| ModelBasedNineRoomAgent | 200 | 200 | ⚠️ INCOMPLETO |

### 九室盲环境 | Nine Rooms Blind

| Agent | Total Cost | Steps | Status |
|-------|-----------|-------|--------|
| BlindNineRoomAgent | 150 | 300 | ⚠️ INCOMPLETO |
| RandomAgent | ~450 | 300 | ⚠️ INCOMPLETO |

---

## 🎯 核心概念 | Core Concepts

### 环境 | Environment
- **确定性环境**：动作结果可预测
- **随机环境**：动作结果具有概率性

### 代理 | Agent
- **反应式代理**：感知→动作的直接映射
- **基于模型的代理**：维护内部世界模型
- **盲代理**：部分可观测环境下的决策

### 性能指标 | Performance Metrics
- **总成本（Total Cost）**：完成任务的总代价
- **步数（Steps）**：模拟执行的步数
- **状态（Status）**：任务完成状态

---

## 📝 许可证 | License

MIT License

---

## 👨‍💻 作者 | Author

Intelligent Agents Course - 智能代理课程

---

```
SentinelMind © 2024 - 智能代理模拟框架
```
