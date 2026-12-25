---
name: engine-neural-build
description: Built strategy engine and neural supervisor for quantitative research workspace
metadata:
  type: project
  date: 2026-12-25
---

Built research_engine.py (strategy backtester with moving-average crossover and breakout rules, trade recording with fees/slippage, checkpoint/resume support) and neural_supervisor.py (small CPU neural network learning four rankings: profit, risk, consistency, accuracy from rule settings). Engine test produced all required output fields: final_capital, total_return, peak_drawdown, win_rate, best_seed, completed_trials. Both files use standard library only, follow project ISO 8601 timestamp convention, and integrate with Research/ directory structure.