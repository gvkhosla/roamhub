# The programs that find, sort and count

`cloud.py` runs one update from start to end, the others are its steps. Each says at its top what it does. What they remember (`*.json`) is kept elsewhere, except for what never changes by itself:

- `base.json`: the first 1,320 plugins, from The First Week
- `questions.json`, `ideas-question.json`, `feed-question.json`: what the model is asked
- `ideas-cut.json`: how sure it must be for each common idea
- `off.json`: plugins taken off by hand, and why (../docs/running.md)

More: [how it works](../docs/how-it-works.md), [how it is kept running](../docs/running.md), [what was decided, and why](../docs/decisions.md).
