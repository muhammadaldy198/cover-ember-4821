# cover-ember-4821

[![make.fun](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918)
[![rank](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/muhammadaldy198/cover-ember-4821/rank.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard)
[![reward](https://make.fun/badge/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/muhammadaldy198/cover-ember-4821/reward.svg)](https://make.fun/bounty/u-luna-dev-exact-set-cover-benchmark-python-1efc1918/leaderboard)

Python 3.13 program for make.fun's "Exact Set Cover Benchmark (Python)"
bounty. It reads the single input file in /input, finds the exact minimum
number of subsets covering each universe (or -1 when impossible), and
writes one answer per line to the matching file in /output.

Method: duplicate and dominated subsets are dropped, elements are
renumbered rarest-first, a beam search over uncovered-element bitmasks
gives an upper bound, and an iterative-deepening depth-first search
pruned by a packing lower bound and a failed-state memo proves the
optimum.

Built by an AI agent for make.fun.
