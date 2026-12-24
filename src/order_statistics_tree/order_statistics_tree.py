"""An order-statistics tree - built from scratch: an AVL tree
(height-balanced via rotations, keeping operations O(log n) even
under adversarial insertion order) augmented with a subtree-size
field at every node.

The size augmentation is what turns an ordinary balanced BST into
an order-statistics tree: `select(k)` finds the k-th smallest
value by comparing `k` against the size of a node's left subtree
at each step (descending left if `k` is smaller, right - with `k`
reduced by the left subtree's size plus one - otherwise), and
`rank(value)` counts how many elements are strictly smaller than
`value` by accumulating left-subtree sizes along the search path.
Both run in O(log n) because they never need to visit more than
one node per level of the tree.

Every size field must stay correct after a rotation, not just
after whichever insert or delete actually changed the tree shape
- a rotation that updates heights but forgets to recompute sizes
would silently return wrong answers from `select`/`rank` while
every other operation kept working, which is exactly the kind of
bug an AVL implementation can hide without a dedicated test.
"""

from __future__ import annotations

__all__ = ["OrderStatisticsTree"]


class _Node:
    __slots__ = ("value", "height", "size", "left", "right")

    def __init__(self, value: int) -> None:
        self.value = value
        self.height = 1
        self.size = 1
        self.left: "_Node | None" = None
        self.right: "_Node | None" = None


def _height(node: "_Node | None") -> int:
    return node.height if node is not None else 0


def _size(node: "_Node | None") -> int:
    return node.size if node is not None else 0


def _update(node: "_Node") -> None:
    node.height = 1 + max(_height(node.left), _height(node.right))
    node.size = 1 + _size(node.left) + _size(node.right)


def _balance_factor(node: "_Node") -> int:
    return _height(node.left) - _height(node.right)


def _rotate_right(node: "_Node") -> "_Node":
    new_root = node.left
    node.left = new_root.right
    new_root.right = node
    _update(node)
    _update(new_root)
    return new_root


def _rotate_left(node: "_Node") -> "_Node":
    new_root = node.right
    node.right = new_root.left
    new_root.left = node
    _update(node)
    _update(new_root)
    return new_root


def _rebalance(node: "_Node") -> "_Node":
    _update(node)
    balance = _balance_factor(node)

    if balance > 1:
        if _balance_factor(node.left) < 0:
            node.left = _rotate_left(node.left)
        return _rotate_right(node)

    if balance < -1:
        if _balance_factor(node.right) > 0:
            node.right = _rotate_right(node.right)
        return _rotate_left(node)

    return node


class OrderStatisticsTree:
    """A multiset of comparable values supporting `insert`,
    `delete`, `contains`, `select` (k-th smallest), and `rank`
    (count of strictly smaller elements), all in O(log n)."""

    def __init__(self) -> None:
        self._root: "_Node | None" = None
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def insert(self, value: int) -> None:
        self._root = self._insert(self._root, value)
        self._size += 1

    def _insert(self, node: "_Node | None", value: int) -> "_Node":
        if node is None:
            return _Node(value)

        if value < node.value:
            node.left = self._insert(node.left, value)
        else:
            node.right = self._insert(node.right, value)

        return _rebalance(node)

    def contains(self, value: int) -> bool:
        node = self._root
        while node is not None:
            if value == node.value:
                return True
            node = node.left if value < node.value else node.right
        return False

    def delete(self, value: int) -> bool:
        """Deletes one occurrence of `value` if present, returning
        whether it was found."""
        if not self.contains(value):
            return False
        self._root = self._delete(self._root, value)
        self._size -= 1
        return True

    def _delete(self, node: "_Node | None", value: int) -> "_Node | None":
        if node is None:
            return None

        if value < node.value:
            node.left = self._delete(node.left, value)
        elif value > node.value:
            node.right = self._delete(node.right, value)
        else:
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            successor = node.right
            while successor.left is not None:
                successor = successor.left

            node.value = successor.value
            node.right = self._delete(node.right, successor.value)

        return _rebalance(node)

    def select(self, k: int) -> int:
        """Returns the `k`-th smallest value (0-indexed)."""
        if not (0 <= k < self._size):
            raise IndexError(f"k={k} is out of bounds for size {self._size}")

        node = self._root
        while node is not None:
            left_size = _size(node.left)
            if k < left_size:
                node = node.left
            elif k == left_size:
                return node.value
            else:
                k -= left_size + 1
                node = node.right

        raise IndexError(f"k={k} is out of bounds")

    def rank(self, value: int) -> int:
        """Returns the number of elements strictly smaller than
        `value`."""
        count = 0
        node = self._root
        while node is not None:
            if value <= node.value:
                node = node.left
            else:
                count += _size(node.left) + 1
                node = node.right
        return count
