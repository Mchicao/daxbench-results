# DAXBench results

DAXBench measures how often language models produce correct DAX, the formula and query language used by Power BI. This release covers 12 recorded model configurations evaluated on a 41-task suite.

## How a run works

1. Give a model a task and the model context it needs to write DAX. Some configurations can revise their answers after syntax feedback.
2. Evaluate the submitted DAX in Power BI and compare the resulting value or table with the expected result.
3. Count the tasks that pass and divide by the number evaluated. The recorded leaderboard uses the score for the evaluated expression after any applicable output cleanup.

The [leaderboard](results/leaderboard.csv) contains aggregate pass counts and accuracy for each configuration. Three Gemma 4 12B QAT configurations scored 41 out of 41 in this snapshot. Scores describe the recorded model and setup on this suite. They do not establish how those models will perform on other datasets or with other evaluation setups.

The [scoring code](scoring/comparison.py) includes the reusable comparison logic. To apply the method to your own tasks, supply your own Power BI model, questions, expected answers, and a connection that can execute DAX. The original evaluation materials are held privately.
