# One-day Python strategy engine and neural supervisor

[Original plan](https://chatgpt.com/space/page_c18469dae8b88191baa29176521b6319)

Day one succeeds when the Python engine tests simple strategies and the small neural supervisor starts learning from those results. Run on an i7-5600U with 8 GB of shared RAM and no GPU.

## In scope

- **Engine agent** builds the Python backtester. Generate distinct rules in small batches, include costs, record every trial and resume interrupted runs.

- **Model agent** builds a small CPU neural network that learns four separate rankings for profit, risk, consistency and accuracy. A strategy may appear on several lists. Keep final test results hidden from the model.

- **Research agent** checks usable dates, timestamps, rights and gaps. Define testable ideas for price direction, move size, cross-market delays, Level 2 order books, noise filters and Monte Carlo simulations. Verify the available history before relying on six months of ticks.

- **Independent test agent** checks trades by hand, tests for future data leaking into signals, and runs the search on random noise. Measure speed and peak memory. Check promising results on later dates and account for how many rules were tried.

## Proposed one-day handoff

**Hour 1.** Check Ubuntu on WSL, set up a fresh Python environment and agree on a sample trial record. Use Windows Python if WSL fails. The December 25 inventory lists 4,227 completed daily tasks. Have the research agent verify one instrument’s dates, prices and permitted use. Start with made-up data if needed.

**Hours 2–5.** The engine agent tests moving-average and breakout rules with the same starting capital and position sizing. Trade at the next open after a closing signal. Record trial ID, settings, seed, data version, dates, fees, slippage, net return, worst drop from a peak, returns by period, and correct and total direction calls. The model agent tests four outputs on sample records. The test agent checks a known trade, a no-trade case and a rule that wins on accuracy but loses money.

**Hours 6–7.** Start with a random batch. Train a small network (roughly 10,000 parameters) to predict each score from rule settings. Save the model and run state outside temporary storage. For the next batch, give each ranking an equal share of 80% of slots and pick 20% at random. Skip repeats and log why each rule was picked. Compare each list against a separate random search with the same budget.

**Hour 8.** Reload the checkpoint, resume without repeating trials and report completed tests, elapsed time, peak memory and training progress. Label synthetic results clearly. A working loop can pass even if the model has yet to beat random choice.

## Further research

Test lead and lag between instruments, order book pressure, filters that use only past data, and simulated price paths. Measure prediction accuracy alongside how often the model makes a prediction. Check costs, delays and fresh data before claiming an edge.

## How to compare strategies

**Proposed scoring.** Rank profit by return after costs, risk by smallest peak-to-trough drop, consistency by share of profitable time periods and accuracy by share of correct next-day direction calls. Show the number of calls and trades beside each result. Set minimum activity and period counts before testing. Keep thin results visible but unranked. Leave a list empty if no rule qualifies.

## Handoff

The project owner will start coding. The agent roles above describe how to split the work. When the owner returns, review the actual code and run results before updating research priorities or testing claims.
