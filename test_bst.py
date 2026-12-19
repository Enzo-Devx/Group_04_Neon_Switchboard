from bst import SwitchBST
from game_logic import INITIAL_SWITCHES, NeonSwitchboardGame


def keys(items: list[tuple[int, str]]) -> list[int]:
    return [k for k, _ in items]


def run_all_tests() -> None:
    # 1. Exact page-5 BST checks (auto-balancing OFF)
    bst = SwitchBST()
    for k, lbl in INITIAL_SWITCHES:
        ok, _, _ = bst.insert(k, lbl)
        assert ok

    assert keys(bst.preorder()) == [40, 30, 25, 35, 50, 45, 60]
    assert keys(bst.inorder()) == [25, 30, 35, 40, 45, 50, 60]
    assert keys(bst.postorder()) == [25, 35, 30, 45, 60, 50, 40]
    assert keys(bst.level_order()) == [40, 30, 50, 25, 35, 45, 60]

    node45, path45, _ = bst.search_with_path(45)
    assert node45 is not None and node45.data == "B" and path45 == [40, 50, 45]

    node47, path47, msg47 = bst.search_with_path(47)
    assert node47 is None and path47 == [40, 50, 45] and "right" in msg47

    rep = bst.report()
    assert (rep["min"], rep["max"], rep["height"], rep["root_bf"]) == (25, 60, 2, 0)
    print("PASS: Initial traversals, searches (45 & 47), and tree report.")

    # 2. Sequential mutations (Steps 1–6) + data preservation check
    ok, _, _ = bst.insert(47, "CD")
    assert ok and bst.height() == 3 and bst.count_nodes() == 8

    ok_dup, _, _ = bst.insert(47, "XX")
    assert not ok_dup and bst.count_nodes() == 8
    n47, _, _ = bst.search_with_path(47)
    assert n47 is not None and n47.data == "CD"

    ok, data, _ = bst.delete(25)
    assert ok and data == "A"
    n30, _, _ = bst.search_with_path(30)
    assert n30 is not None and n30.left is None

    ok, data, _ = bst.delete(30)
    assert ok and data == "BC" and bst.root.left.key == 35 and bst.root.left.data == "C"

    ok, data, _ = bst.delete(40)
    assert (
        ok
        and data == "AB"
        and bst.root.key == 45
        and bst.root.data == "B"
        and bst.root.right.left.key == 47
        and bst.root.right.left.data == "CD"
    )

    assert bst.inorder() == [(35, "C"), (45, "B"), (47, "CD"), (50, "AC"), (60, "AD")]
    print("PASS: Steps 1–6 mutations and original game data preserved.")

    # 3. Group 4 PDF trace: Press switch 30 first
    g = NeonSwitchboardGame()
    assert g.get_special_switch_key() == 30
    ok, _ = g.take_move("30")
    assert ok and g.lit == {"B", "C", "D"}
    assert g.get_special_switch_key() == 35
    # Pressing 35 (C + extra D) must flip C and D off -> only B left
    ok, _ = g.take_move("35")
    assert ok and g.lit == {"B"}
    print("PASS: PDF Group 4 trace (press 30 -> BCD on, next special 35 -> flips C & D).")

    # 4. Invalid / blank / missing / removed inputs charge no turn or score
    g2 = NeonSwitchboardGame()
    for bad in ("", "   ", "abc", "30.5", "99"):
        ok, _ = g2.take_move(bad)
        assert not ok and g2.move_count == 0 and g2.score == 0
    assert g2.take_move("25")[0]
    assert not g2.take_move("25")[0] and g2.move_count == 1  # removed ID rejected
    print("PASS: Blank, non-integer, missing, and removed IDs rejected safely.")

    # 5. Full WIN path (25 -> 30 -> 35 -> 47) + AVL RL repair + Replay reset
    g3 = NeonSwitchboardGame()
    assert g3.take_move("25")[0]  # {A}
    assert g3.take_move("30")[0]  # {A,B,C,D}
    assert g3.take_move("35")[0]  # {A,B} -> root 40 now BF = -3!
    assert g3.bst.report()["root_bf"] == -3

    avl_copy = g3.bst.clone()
    before_in = keys(avl_copy.inorder())
    avl_copy.repair_avl()
    assert avl_copy.is_balanced() and keys(avl_copy.inorder()) == before_in

    assert g3.take_move("47")[0]
    assert g3.game_over and g3.won and g3.lit == {"A", "B", "C", "D"}

    g3.reset("Tester")
    assert g3.move_count == 0 and g3.score == 0 and g3.lit == set()
    assert g3.bst.count_nodes() == 7 and keys(g3.bst.level_order()) == [40, 30, 50, 25, 35, 45, 60]
    print("PASS: Win path, AVL RL repair (unchanged inorder), and Replay reset.")

    # 6. Loss path (4 moves, not all lamps lit)
    g4 = NeonSwitchboardGame()
    for pick in ("30", "35", "25", "45"):
        g4.take_move(pick)
    assert g4.game_over and not g4.won
    print("PASS: Loss condition detected cleanly.")

    print("\nALL TESTS PASSED!")


if __name__ == "__main__":
    run_all_tests()