import random

import pytest

from order_statistics_tree import OrderStatisticsTree


class TestOrderStatisticsTree:
    def test_select_returns_the_kth_smallest_value(self):
        tree = OrderStatisticsTree()
        values = [5, 3, 8, 1, 9, 2, 7, 4, 6]
        for value in values:
            tree.insert(value)

        for k, expected in enumerate(sorted(values)):
            assert tree.select(k) == expected

    def test_rank_counts_strictly_smaller_elements(self):
        tree = OrderStatisticsTree()
        values = [5, 3, 8, 1, 9]
        for value in values:
            tree.insert(value)

        assert tree.rank(5) == 2
        assert tree.rank(0) == 0
        assert tree.rank(100) == 5

    def test_contains_finds_inserted_values(self):
        tree = OrderStatisticsTree()
        tree.insert(5)
        assert tree.contains(5)
        assert not tree.contains(99)

    def test_delete_removes_a_value(self):
        tree = OrderStatisticsTree()
        for value in [5, 3, 8]:
            tree.insert(value)
        assert tree.delete(5)
        assert not tree.contains(5)
        assert len(tree) == 2

    def test_delete_of_a_missing_value_returns_false(self):
        tree = OrderStatisticsTree()
        tree.insert(5)
        assert not tree.delete(99)

    def test_select_out_of_bounds_raises(self):
        tree = OrderStatisticsTree()
        tree.insert(5)
        with pytest.raises(IndexError):
            tree.select(5)

    def test_len_tracks_the_number_of_elements(self):
        tree = OrderStatisticsTree()
        tree.insert(1)
        tree.insert(2)
        tree.delete(1)
        assert len(tree) == 1

    def test_duplicate_values_are_all_preserved(self):
        tree = OrderStatisticsTree()
        for value in [3, 3, 3, 1, 5]:
            tree.insert(value)
        assert len(tree) == 5
        assert tree.select(0) == 1
        assert tree.select(1) == 3
        assert tree.select(3) == 3

    def test_inserting_in_ascending_order_still_stays_balanced_enough_to_work(self):
        """A plain unbalanced BST degenerates into a linked list
        under sorted-order insertion; this exercises the AVL
        rotations that keep select/rank correct (and, implicitly,
        fast) even in that adversarial case."""
        tree = OrderStatisticsTree()
        for value in range(200):
            tree.insert(value)
        for k in range(200):
            assert tree.select(k) == k


class TestRandomStressAgainstSortedList:
    def test_many_random_operations_match_a_sorted_list(self):
        """The core correctness property: select, rank, contains,
        and size must all match an independently maintained sorted
        list, across many random sequences of insert/delete/
        contains operations - this is the strongest available
        check that subtree sizes stay correct through every
        rotation, not just through whichever operation happened to
        trigger it."""
        rng = random.Random(1)
        for _ in range(30):
            tree = OrderStatisticsTree()
            reference = []

            for _ in range(150):
                value = rng.randint(0, 100)
                choice = rng.random()
                if choice < 0.6:
                    tree.insert(value)
                    reference.append(value)
                elif choice < 0.9:
                    existed = value in reference
                    assert tree.delete(value) == existed
                    if existed:
                        reference.remove(value)
                else:
                    assert tree.contains(value) == (value in reference)

            sorted_reference = sorted(reference)
            for k, expected in enumerate(sorted_reference):
                assert tree.select(k) == expected

            for value in range(0, 105, 5):
                expected_rank = sum(1 for x in reference if x < value)
                assert tree.rank(value) == expected_rank

            assert len(tree) == len(reference)
