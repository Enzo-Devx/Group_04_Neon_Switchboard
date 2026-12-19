from collections import deque


class Node:
    """One BST node holding an integer switch ID, its lamp label, and child links."""

    def __init__(self, key: int, data: str):
        self.key = key
        self.data = data
        self.left: Node | None = None
        self.right: Node | None = None


class SwitchBST:
    """Binary Search Tree storing active Neon Switchboard switches."""

    def __init__(self):
        self.root: Node | None = None

    def clear(self) -> None:
        self.root = None

    def insert(self, key: int, data: str) -> tuple[bool, list[int], str]:
        """Insert (key, data). Rejects duplicates without altering the existing node."""
        if self.root is None:
            self.root = Node(key, data)
            return True, [key], f"Inserted switch {key} ({data}) as root."

        path: list[int] = []
        curr = self.root
        while True:
            path.append(curr.key)
            if key == curr.key:
                return (
                    False,
                    path,
                    f"Rejected duplicate ID {key}; existing data ({curr.data}) kept.",
                )
            if key < curr.key:
                if curr.left is None:
                    curr.left = Node(key, data)
                    return (
                        True,
                        path + [key],
                        f"Inserted switch {key} ({data}) as left child of {curr.key}.",
                    )
                curr = curr.left
            else:
                if curr.right is None:
                    curr.right = Node(key, data)
                    return (
                        True,
                        path + [key],
                        f"Inserted switch {key} ({data}) as right child of {curr.key}.",
                    )
                curr = curr.right

    def search_with_path(self, key: int) -> tuple[Node | None, list[int], str]:
        """Compare one key at a time via child links and return (node, path, message)."""
        if self.root is None:
            return None, [], "Tree is empty."

        path: list[int] = []
        curr = self.root
        while curr is not None:
            path.append(curr.key)
            if key == curr.key:
                return curr, path, f"Found switch {key} ({curr.data})."
            if key < curr.key:
                if curr.left is None:
                    return (
                        None,
                        path,
                        f"Switch {key} not found (left link of {curr.key} is empty).",
                    )
                curr = curr.left
            else:
                if curr.right is None:
                    return (
                        None,
                        path,
                        f"Switch {key} not found (right link of {curr.key} is empty).",
                    )
                curr = curr.right
        return None, path, f"Switch {key} not found."

    def _min_node(self, node: Node) -> Node:
        curr = node
        while curr.left is not None:
            curr = curr.left
        return curr

    def _max_node(self, node: Node) -> Node:
        curr = node
        while curr.right is not None:
            curr = curr.right
        return curr

    def delete(self, key: int) -> tuple[bool, str | None, str]:
        """Delete key handling leaf, one-child, and two-child (inorder successor) cases."""
        self.root, deleted, removed_data, msg = self._delete_rec(self.root, key)
        return deleted, removed_data, msg

    def _delete_rec(
        self, node: Node | None, key: int
    ) -> tuple[Node | None, bool, str | None, str]:
        if node is None:
            return None, False, None, f"Switch {key} not found; nothing deleted."

        if key < node.key:
            node.left, deleted, removed_data, msg = self._delete_rec(node.left, key)
            return node, deleted, removed_data, msg
        if key > node.key:
            node.right, deleted, removed_data, msg = self._delete_rec(node.right, key)
            return node, deleted, removed_data, msg

        removed_data = node.data
        # Case 1: leaf
        if node.left is None and node.right is None:
            return None, True, removed_data, f"Deleted leaf switch {key} ({removed_data})."
        # Case 2: one child
        if node.left is None:
            child_key = node.right.key
            return (
                node.right,
                True,
                removed_data,
                f"Deleted one-child switch {key}; promoted right child {child_key}.",
            )
        if node.right is None:
            child_key = node.left.key
            return (
                node.left,
                True,
                removed_data,
                f"Deleted one-child switch {key}; promoted left child {child_key}.",
            )
        # Case 3: two children -> replace with inorder successor (key AND data)
        succ = self._min_node(node.right)
        succ_key, succ_data = succ.key, succ.data
        node.key, node.data = succ_key, succ_data
        node.right, _, _, _ = self._delete_rec(node.right, succ_key)
        return (
            node,
            True,
            removed_data,
            f"Deleted two-child switch {key}; replaced with successor {succ_key} ({succ_data}).",
        )

    # --- Traversals (child links only; FIFO deque for BFS) ---

    def preorder(self) -> list[tuple[int, str]]:
        out: list[tuple[int, str]] = []

        def _walk(node: Node | None) -> None:
            if node is None:
                return
            out.append((node.key, node.data))
            _walk(node.left)
            _walk(node.right)

        _walk(self.root)
        return out

    def inorder(self) -> list[tuple[int, str]]:
        out: list[tuple[int, str]] = []

        def _walk(node: Node | None) -> None:
            if node is None:
                return
            _walk(node.left)
            out.append((node.key, node.data))
            _walk(node.right)

        _walk(self.root)
        return out

    def postorder(self) -> list[tuple[int, str]]:
        out: list[tuple[int, str]] = []

        def _walk(node: Node | None) -> None:
            if node is None:
                return
            _walk(node.left)
            _walk(node.right)
            out.append((node.key, node.data))

        _walk(self.root)
        return out

    def level_order(self) -> list[tuple[int, str]]:
        if self.root is None:
            return []
        out: list[tuple[int, str]] = []
        queue: deque[Node] = deque([self.root])
        while queue:
            curr = queue.popleft()
            out.append((curr.key, curr.data))
            if curr.left is not None:
                queue.append(curr.left)
            if curr.right is not None:
                queue.append(curr.right)
        return out

    # --- Tree Metrics ---

    def height(self, node: Node | None = None, _use_root: bool = True) -> int:
        target = self.root if _use_root else node
        if target is None:
            return -1
        return 1 + max(
            self.height(target.left, _use_root=False),
            self.height(target.right, _use_root=False),
        )

    def balance_factor(self, node: Node | None) -> int:
        if node is None:
            return 0
        lh = self.height(node.left, _use_root=False)
        rh = self.height(node.right, _use_root=False)
        return lh - rh

    def min_key(self) -> int | None:
        return None if self.root is None else self._min_node(self.root).key

    def max_key(self) -> int | None:
        return None if self.root is None else self._max_node(self.root).key

    def count_nodes(self) -> int:
        def _count(node: Node | None) -> int:
            if node is None:
                return 0
            return 1 + _count(node.left) + _count(node.right)

        return _count(self.root)

    def is_balanced(self) -> bool:
        def _check(node: Node | None) -> bool:
            if node is None:
                return True
            if abs(self.balance_factor(node)) > 1:
                return False
            return _check(node.left) and _check(node.right)

        return _check(self.root)

    def report(self) -> dict:
        return {
            "min": self.min_key(),
            "max": self.max_key(),
            "height": self.height(),
            "root_bf": self.balance_factor(self.root),
            "count": self.count_nodes(),
            "balanced": self.is_balanced(),
        }

    def clone(self) -> "SwitchBST":
        """Deep copy preserving exact tree structure (used for non-destructive AVL preview)."""
        copy_tree = SwitchBST()

        def _copy(node: Node | None) -> Node | None:
            if node is None:
                return None
            new_node = Node(node.key, node.data)
            new_node.left = _copy(node.left)
            new_node.right = _copy(node.right)
            return new_node

        copy_tree.root = _copy(self.root)
        return copy_tree

    # --- AVL Repair (LL, RR, LR, RL) ---

    def _rotate_right(self, y: Node) -> Node:
        x = y.left
        assert x is not None
        t2 = x.right
        x.right = y
        y.left = t2
        return x

    def _rotate_left(self, x: Node) -> Node:
        y = x.right
        assert y is not None
        t2 = y.left
        y.left = x
        x.right = t2
        return y

    def repair_avl(self) -> list[str]:
        """Rebalance the tree in place and return a log of rotations performed."""
        logs: list[str] = []

        def _rebalance(node: Node | None) -> Node | None:
            if node is None:
                return None
            node.left = _rebalance(node.left)
            node.right = _rebalance(node.right)

            bf = self.balance_factor(node)
            if bf > 1:
                left_bf = self.balance_factor(node.left)
                if left_bf < 0:
                    logs.append(
                        f"LR rotation at {node.key} (BF={bf:+d}): "
                        f"left-rotate {node.left.key}, then right-rotate {node.key}"
                    )
                    node.left = self._rotate_left(node.left)
                    node = self._rotate_right(node)
                else:
                    logs.append(f"LL rotation at {node.key} (BF={bf:+d}): right-rotate {node.key}")
                    node = self._rotate_right(node)
            elif bf < -1:
                right_bf = self.balance_factor(node.right)
                if right_bf > 0:
                    logs.append(
                        f"RL rotation at {node.key} (BF={bf:+d}): "
                        f"right-rotate {node.right.key}, then left-rotate {node.key}"
                    )
                    node.right = self._rotate_right(node.right)
                    node = self._rotate_left(node)
                else:
                    logs.append(f"RR rotation at {node.key} (BF={bf:+d}): left-rotate {node.key}")
                    node = self._rotate_left(node)
            return node

        passes = 0
        while not self.is_balanced() and passes < 20:
            self.root = _rebalance(self.root)
            passes += 1

        if not logs:
            logs.append("Tree is already AVL-balanced (all node balance factors in {-1, 0, +1}).")
        return logs