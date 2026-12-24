# order-statistics-tree

An order-statistics tree - built entirely from scratch: an AVL
tree (height-balanced via rotations) augmented with a subtree-size
field at every node, answering `select` (k-th smallest) and
`rank` (count of strictly smaller elements) in O(log n).

## Decisions worth knowing

- **The size augmentation is what turns an ordinary balanced BST
  into an order-statistics tree**: `select(k)` compares `k`
  against a node's left-subtree size at each step, descending left
  if `k` is smaller, or right with `k` reduced by the left
  subtree's size plus one otherwise; `rank(value)` accumulates
  left-subtree sizes along the search path whenever it steps right
  past a value smaller than the query.
- **Every size field must stay correct after a rotation, not just
  after whichever insert or delete triggered it** - a rotation
  that updates heights but forgets to recompute sizes would
  silently return wrong `select`/`rank` answers while every other
  operation kept working. `_update` always recomputes both height
  and size together, and both rotation helpers call it on every
  node whose children changed.
- **AVL balancing specifically (not a plain unbalanced BST) is
  what keeps `select`/`rank` at O(log n) even under adversarial
  insertion order** - inserting already-sorted values into a plain
  BST degenerates it into a linked list, which the dedicated
  ascending-insertion test exercises directly.
- **Deletion of a node with two children replaces its value with
  its in-order successor's value**, then deletes that successor
  node (which has at most one child) recursively - the standard
  BST deletion technique, applied here with the usual AVL
  rebalancing on the way back up.

## Usage

```python
from order_statistics_tree import OrderStatisticsTree

scores = OrderStatisticsTree()
for score in [72, 88, 95, 61, 79, 84, 90]:
    scores.insert(score)

scores.select(len(scores) // 2)   # the median score
scores.rank(84)                     # how many scores are below 84
```

## Tests

`pytest` (10 tests) plus an end-to-end demo: an exam-scores
median/percentile scenario, a duplicate-values case, a dedicated
ascending-order-insertion test (the adversarial case for an
unbalanced BST), and 30 random trials (150 mixed insert/delete/
contains operations each) matched against an independently
maintained sorted list.

- `test_many_random_operations_match_a_sorted_list` is the
  strongest available correctness check - confirming `select`,
  `rank`, `contains`, and size all agree with a sorted list across
  many random operation sequences, which is exactly the check that
  would catch a size field left stale after some rotation path.

## Known limitations

- Values must be directly comparable with `<`; there is no
  support for a custom comparator or key function.
- No bulk-build-from-sorted-list optimization - every value is
  inserted one at a time, each triggering its own rebalancing.
