# Neon Switchboard — Group 4

**CS213 Data Structures and Algorithms • Final Lab Exam**  
**Repository:** [https://github.com/Enzo-Devx/Group_04_Neon_Switchboard](https://github.com/Enzo-Devx/Group_04_Neon_Switchboard)

A graphical Python game built with **Tkinter** where every turn is controlled by a single **Binary Search Tree (BST)**. Lamps **A, B, C, and D** start **OFF**—flip switches over **4 moves** to leave all four lamps **ON** before your turns run out.

---

## Members & Roles

| Role | Member | GitHub | Scope / Responsibility |
| :--- | :--- | :--- | :--- |
| **Game Producer / Team Leader** *(plus Core Implementation)* | **Milan Mojello** *(Leader)* | [@Enzo-Devx](https://github.com/Enzo-Devx) | Repository setup, `bst.py`, `game_logic.py`, `game.py`, `test_bst.py`, `.gitignore`, `screenshots/`, and `README.md` |
| **Lead Game Programmer** | Dairjen Abasolo | — | BST structure review, search/deletion trace verification, and demo support |
| **Gameplay and Logic Programmer** | Joniel Amoguis | — | Turn rules, level-order `★+D` logic review, input validation checks, and demo support |
| **Game Designer and Writer** | Karioca Leigh Ceniza | [@khailleigh](https://github.com/khailleigh) | Interface layout review, rules/story copy, and walkthrough framing |
| **QA Tester and Documentation Lead** | Jasper Emano | — | Test verification, `contributions.md` coordination, and demo documentation |

---

## Project Structure

```text
Group_04_Neon_Switchboard/
├── bst.py              # Pure BST node/tree operations, traversals, metrics, and AVL repair
├── game_logic.py       # Turn loop, Group 4 level-order rule, D-Shield, scoring, input validation
├── game.py             # Offline Tkinter GUI, live BST canvas, lamp preview, and AVL inspector
├── test_bst.py         # Automated checks for page-5 BST tests, Group 4 trace, AVL, and game states
├── .gitignore          # Excludes __pycache__/ and *.pyc
├── screenshots/        # Test output, before/after BST states, AVL preview, win screen, and repo view
├── README.md           # Project documentation
└── contributions.md    # Individual member roles, completed work, and supporting evidence
```

---

## Library Setup & Prerequisites

* **Python 3.10 or newer** (required for `X | None` type hints used in `bst.py` and `game.py`)
* **Built-in standard library only — no `pip install` needed:**
  * `tkinter` (GUI window, canvases, buttons, and dialogs)
  * `collections.deque` (FIFO queue for level-order breadth-first traversal)
* Runs **offline** with no console input required during play.

> **Windows note:** If Python reports `ModuleNotFoundError: No module named 'tkinter'`, re-run the Python installer, click **Modify**, and enable **tcl/tk and IDLE**.

---

## Launch Steps

1. **Clone the repository** (or download and extract the ZIP):
   ```powershell
   git clone [https://github.com/Enzo-Devx/Group_04_Neon_Switchboard.git](https://github.com/Enzo-Devx/Group_04_Neon_Switchboard.git)
   cd Group_04_Neon_Switchboard
   ```

2. **Run the automated BST and gameplay tests:**
   ```powershell
   py test_bst.py
   ```
   *(On macOS/Linux or if `py` is unavailable, run `python test_bst.py` or `python3 test_bst.py`.)*  
   Expected output: six `PASS:` lines ending in `ALL TESTS PASSED!`.

3. **Launch the graphical game:**
   ```powershell
   py game.py
   ```
   *(Or `python game.py` / `python3 game.py`.)*  
   Tip: Maximize the game window so the full BST canvas (including node `60`), `Start / Replay` button, and tree report bar display without clipping. Click **Start / Replay** once after entering a player name so it registers on the end-game summary modal.

---

## Controls

| Control | Action |
| :--- | :--- |
| **Player** field + **Start / Replay** | Enter your player name and start or reset the game (restores the initial 7-node BST, clears lamps, and resets score, moves, and `D-Shield`). |
| **Switch buttons** (level order) | Hover to preview which lamps will toggle (`green ring` = ON preview, `red ring` = OFF preview); click to press a switch and spend a move. The amber `★+D` button marks the 2nd switch in level order. |
| **Arm D-Shield (1 left)** | Toggle the one-time insulator power-up on or off before pressing the special `★+D` switch. |
| **Manual ID input** + **Press ID** (or `Enter`) | Submit a switch ID by typing it; rejects blank, non-integer, missing, or already-removed IDs without charging a turn or points. |
| **Search Only** | Trace the BST search path in cyan for the typed ID without consuming a move or modifying the tree. |
| **Test Insert ID / Label** + **Insert into BST** | Manually insert a switch node into the live BST to demonstrate insertion placement and duplicate-ID rejection. |
| **AVL Repair Preview** | Open the non-destructive before/after inspector to view the live tree, load the skewed demo (`40 → 50 → 60`, RR imbalance), or apply AVL repair to the live tree. |

---

## Win and Loss Rules

* **Starting state:** Lamps **A, B, C, and D** are all **OFF**, and the BST starts with 7 switches inserted in this exact order (auto-balancing OFF):  
  `(40, "AB"), (30, "BC"), (50, "AC"), (25, "A"), (35, "C"), (45, "B"), (60, "AD")`
* **Turn action:** Select **1 active switch per move** for **4 total moves**. Each switch flips every lamp on its label (`OFF → ON`, `ON → OFF`).
* **Win:** All **4 lamps (`A, B, C, D`) are ON** after Move 4.
* **Loss:** Fewer than 4 lamps are ON after Move 4.
* **Scoring:**
  * `+10 × (number of lit lamps)` after each move
  * `+50` win bonus
  * `+20` unused `D-Shield` bonus (on win)
  * `+15` path-efficiency bonus if total BST search comparisons across the 4 moves are `≤ 8` (on win)

### Verified Sample Paths

* **PDF Group 4 check (`30` first):** `30` is the 2nd switch in level order (`[40, 30, 50, 25, 35, 45, 60]`), so pressing `30 ("BC")` also flips `D` → lamps **`B, C, D` ON** (`A` OFF). Node `30` is replaced by its inorder successor `35 ("C")`, switch `47 ("CD")` inserts as `45.right`, and the new level order is `[40, 35, 50, 25, 45, 60, 47]`, making **`35 ("C")`** the next special `★+D` switch (pressing `35` flips both `C` and `D` OFF, leaving only `B` ON).
* **Winning path (`25 → 30 → 35 → 47`):** Finishes with `{A, B, C, D}` ON (**Final Score: `180`** — `10 + 40 + 20 + 40 + 50 win + 20 unused D-Shield`; **11 total comparisons**). After Move 3 (`35`), root `40` reaches **`Root BF: -3`**, triggering a real **RL rotation** inside **AVL Repair Preview** (right-rotate `50`, then left-rotate `40`; new root `45`, `Height: 2`, `Root BF: -1`, inorder `[40, 45, 47, 50, 60]` unchanged).
* **Losing path (`30 → 35 → 25 → 45`):** Finishes with `{A, D}` ON (`2/4` lamps).

---

## Tree Operations (`bst.py`)

All active switch records live inside a single `SwitchBST` using integer switch IDs as keys, lamp labels as node data, and `left` / `right` child links (`None` when empty). No secondary list, ID-keyed dictionary, or `sorted()` call replaces tree operations.

| Operation | Implementation Details |
| :--- | :--- |
| **Node & Root** | `Node(key, data, left, right)` linked from `SwitchBST.root`. |
| **Ordering & Insert** | Keys smaller than the current node go left; larger keys go right. Duplicate IDs are rejected without modifying the existing record. |
| **Search** | `search_with_path(key)` compares one key at a time via child links, records the visited path for canvas highlighting, and stops on a match or empty link. |
| **Delete** | Handles **leaf** removal, **one-child** promotion, and **two-child** replacement using the **inorder successor** (copying both key and lamp label, then removing the old successor node). Updates `root` when needed. |
| **Traversals** | **Preorder**, **Inorder**, and **Postorder** via recursion (DFS), plus **Level Order** via `collections.deque` (FIFO queue, BFS). |
| **Tree Report** | Walks left links for **min**, right links for **max**, computes edge-based **height** (`-1` empty, `0` leaf), **root balance factor** (`height(left) - height(right)`), node count, and AVL balance status. |
| **AVL Repair** | `repair_avl()` detects LL, RR, LR, and RL imbalances, restores balance via rotations, logs every rotation performed, and preserves the exact inorder sequence. |

---

## Three Gameplay Changes

1. **Dynamic Insertion & Deletion (Required):** Every used switch is deleted from the BST immediately. Right after **Move 1**, switch **`47`** with label **`"CD"`** is inserted into the live BST (becoming the right child of `45` if `45` is still present).
2. **Level-Order Special `★+D` Rule (Required):** Before each move, **level order (BFS)** is recomputed. The **2nd switch** in that order also flips lamp **`D`** once extra; if `D` is already on its label, the two flips cancel out. Both the switch button and tree node mark this switch with `★+D`.
3. **One-Time `D-Shield` Insulator + Hover Preview (Original):** Players start with one `D-Shield` charge per game. Arming it blocks the extra `+D` flip when pressing the `★+D` switch (only consumed if you press the special switch while armed). Hovering over any switch button also runs a live BST search preview showing which lamps will turn ON or OFF, alongside a comparison-aware Neon Score.

---

## Testing (`test_bst.py`)

Running `py test_bst.py` verifies:
* Initial preorder, inorder, postorder, and level-order sequences (`40, 30, 50, 25, 35, 45, 60`).
* Search paths for existing key `45` (`40 → 50 → 45`) and missing key `47` (stops at empty right link of `45`).
* Initial tree report (`min=25`, `max=60`, `height=2`, `root_bf=0`).
* Sequential mutations Steps 1–6 (insert `47`, reject duplicate `47`, delete leaf `25`, delete one-child `30`, delete two-child root `40`, verify inorder `[(35, "C"), (45, "B"), (47, "CD"), (50, "AC"), (60, "AD")]`).
* PDF Group 4 trace (press `30` first → `{B, C, D}` ON, next special switch `35` → flips `C` and `D` OFF leaving `{B}`).
* Safe rejection of blank, whitespace, non-integer, decimal, missing, and already-removed switch IDs without changing turn count or score.
* Full winning path (`25 → 30 → 35 → 47`), RL AVL repair (balanced with unchanged inorder), replay reset, and losing path detection (`30 → 35 → 25 → 45`).

---

## Screenshots

### 1. Automated BST & Gameplay Tests Passing
![Automated BST and gameplay tests passing](screenshots/01_tests_passing.png)

### 2. Before Move 1 (Initial 7-Node BST)
![Starting game window before move 1](screenshots/02_before_move_1.png)

### 3. Search Path Trace (`45`)
![BST search path highlighting 40 to 50 to 45](screenshots/03_search_path_45.png)

### 4. After Move 1 (`25` Deleted, `47` Inserted)
![Game window after move 1 showing switch 47 inserted](screenshots/04_after_move_1.jpg)

### 5. After Move 2 (`30` Replaced by `35` + Hover Preview)
![Game window after move 2 with all 4 lamps on and hover preview for switch 35](screenshots/05_after_move_2_hover.jpg)

### 6. After Move 3 (`35` Deleted, Root `BF = -3` Imbalance)
![Game window after move 3 showing root balance factor -3 and hover preview for switch 50](screenshots/06_after_move_3_imbalanced.jpg)

### 7. AVL Repair Preview (`RL` Rotation, Unchanged Inorder)
![Before and after AVL repair preview](screenshots/07_avl_repair.png)

### 8. After Move 4 (Final Winning Board)
![Final board after pressing switch 47 with score 180](screenshots/08_after_move_4_win_board.jpg)

### 9. Win Summary Modal
![Win summary modal after move 4](screenshots/09_win_modal.png)

### 10. Public GitHub Repository
![Public GitHub repository view](screenshots/10_github_repo.png)
