from bst import SwitchBST

INITIAL_SWITCHES = [
    (40, "AB"),
    (30, "BC"),
    (50, "AC"),
    (25, "A"),
    (35, "C"),
    (45, "B"),
    (60, "AD"),
]
BONUS_SWITCH = (47, "CD")
LAMPS = ("A", "B", "C", "D")
MAX_MOVES = 4


class NeonSwitchboardGame:
    """Manages Group 4 Neon Switchboard game state strictly via SwitchBST."""

    def __init__(self):
        self.bst = SwitchBST()
        self.player_name = "Player"
        self.lit: set[str] = set()
        self.move_count = 0
        self.score = 0
        self.total_comparisons = 0
        self.game_over = False
        self.won = False

        # 3rd gameplay change: one-time D-Shield insulator
        self.d_shield_available = True
        self.d_shield_armed = False

        # Visual tracking / history (lists only for order display and turn log)
        self.current_level_order: list[tuple[int, str]] = []
        self.last_search_path: list[int] = []
        self.last_search_found: bool | None = None
        self.last_message = ""
        self.newly_inserted_key: int | None = None
        self.history: list[str] = []

        self.reset()

    def reset(self, player_name: str | None = None) -> None:
        if player_name is not None and player_name.strip():
            self.player_name = player_name.strip()

        self.bst = SwitchBST()
        for key, label in INITIAL_SWITCHES:
            self.bst.insert(key, label)

        self.lit = set()
        self.move_count = 0
        self.score = 0
        self.total_comparisons = 0
        self.game_over = False
        self.won = False
        self.d_shield_available = True
        self.d_shield_armed = False

        self.current_level_order = self.bst.level_order()
        self.last_search_path = []
        self.last_search_found = None
        self.newly_inserted_key = None
        self.history = []
        self.last_message = (
            f"Ready, {self.player_name}! Starting 7 switches loaded. "
            "Turn all 4 lamps ON in 4 moves."
        )

    def get_special_switch_key(self) -> int | None:
        """2nd switch in level order flips lamp D once more (cancels if D is on its label)."""
        if len(self.current_level_order) >= 2:
            return self.current_level_order[1][0]
        return None

    def refresh_level_order(self) -> None:
        self.current_level_order = self.bst.level_order()

    def toggle_d_shield(self) -> str:
        if self.game_over:
            return "Game is over — click Replay to start a new run."
        if not self.d_shield_available:
            return "D-Shield already used for this game."
        self.d_shield_armed = not self.d_shield_armed
        state = "ARMED (blocks next special +D flip)" if self.d_shield_armed else "STANDBY"
        self.last_message = f"D-Shield: {state}."
        return self.last_message

    @staticmethod
    def compute_effect(
        label: str, is_special: bool, shield_armed: bool
    ) -> tuple[set[str], str]:
        """Return (effective_flipped_lamps, explanation)."""
        flips: set[str] = set(label)
        if not is_special:
            return flips, f"Label {label} → flips {''.join(sorted(flips)) or 'none'}"

        if shield_armed:
            return (
                flips,
                f"Label {label} (D-Shield blocks extra D) → flips {''.join(sorted(flips)) or 'none'}",
            )

        if "D" in flips:
            flips.remove("D")
            remaining = "".join(sorted(flips)) or "none"
            return flips, f"Label {label} + Special D → D cancels! Flips {remaining}"
        flips.add("D")
        return flips, f"Label {label} + Special D → flips {''.join(sorted(flips))}"

    def preview_switch(self, key: int) -> tuple[set[str], str] | None:
        """Hover preview using BST search (does not modify state or stats)."""
        node, _, _ = self.bst.search_with_path(key)
        if node is None:
            return None
        is_special = key == self.get_special_switch_key()
        return self.compute_effect(node.data, is_special, self.d_shield_armed)

    def _parse_int_id(self, raw_id: str) -> tuple[int | None, str | None]:
        cleaned = raw_id.strip()
        if not cleaned:
            return None, "Blank input rejected — enter an integer switch ID. No turn used."
        try:
            value = int(cleaned)
        except ValueError:
            return (
                None,
                f"Invalid ID '{cleaned}' — whole numbers only. No turn or points charged.",
            )
        return value, None

    def search_only(self, raw_id: str) -> tuple[bool, str]:
        """Trace a BST search without consuming a turn or deleting anything."""
        key, err = self._parse_int_id(raw_id)
        if err is not None:
            self.last_search_path = []
            self.last_search_found = False
            self.last_message = err
            return False, err

        node, path, msg = self.bst.search_with_path(key)
        self.last_search_path = path
        self.last_search_found = node is not None
        path_str = " → ".join(map(str, path)) if path else "(empty)"
        self.last_message = f"[Search Only] Path: {path_str} | {msg}"
        return node is not None, self.last_message

    def take_move(self, raw_id: str) -> tuple[bool, str]:
        """Execute one turn if ID is valid and present in the BST."""
        if self.game_over:
            msg = "Game already finished — click Replay to play again."
            self.last_message = msg
            return False, msg

        key, err = self._parse_int_id(raw_id)
        if err is not None:
            self.last_search_path = []
            self.last_search_found = False
            self.last_message = err
            return False, err

        node, path, search_msg = self.bst.search_with_path(key)
        self.last_search_path = path
        self.last_search_found = node is not None
        path_str = " → ".join(map(str, path)) if path else "(empty)"

        if node is None:
            msg = f"No move taken! Path: {path_str} | {search_msg} (Removed or missing ID.)"
            self.last_message = msg
            return False, msg

        self.total_comparisons += len(path)
        label = node.data
        is_special = key == self.get_special_switch_key()
        shield_used = False

        if is_special and self.d_shield_armed:
            shield_used = True
            self.d_shield_available = False
            self.d_shield_armed = False

        flips, effect_note = self.compute_effect(label, is_special, shield_used)
        for lamp in flips:
            if lamp in self.lit:
                self.lit.remove(lamp)
            else:
                self.lit.add(lamp)

        # Delete used switch from BST
        _, _, del_msg = self.bst.delete(key)
        self.move_count += 1
        self.score += len(self.lit) * 10
        self.newly_inserted_key = None

        insert_note = ""
        if self.move_count == 1:
            ins_ok, _, ins_msg = self.bst.insert(BONUS_SWITCH[0], BONUS_SWITCH[1])
            insert_note = f" | {ins_msg}"
            if ins_ok:
                self.newly_inserted_key = BONUS_SWITCH[0]

        self.refresh_level_order()

        lit_str = ", ".join(sorted(self.lit)) if self.lit else "None"
        turn_summary = (
            f"Move {self.move_count}/{MAX_MOVES}: Switch {key} ({label}) | "
            f"Path: {path_str} | {effect_note} | Lit: {lit_str} | {del_msg}{insert_note}"
        )
        self.history.append(turn_summary)
        self.last_message = turn_summary

        if self.move_count >= MAX_MOVES:
            self.game_over = True
            self.won = len(self.lit) == len(LAMPS)
            if self.won:
                self.score += 50
                if self.d_shield_available:
                    self.score += 20
                if self.total_comparisons <= 8:
                    self.score += 15
                self.last_message += " | RESULT: YOU WIN! All 4 lamps ON."
            else:
                self.last_message += (
                    f" | RESULT: YOU LOSE ({len(self.lit)}/4 lamps ON)."
                )

        return True, self.last_message

    def manual_insert(self, raw_id: str, raw_label: str) -> tuple[bool, str]:
        """Demo/admin insert directly into the BST to show insertion & duplicate rejection."""
        key, err = self._parse_int_id(raw_id)
        if err is not None:
            self.last_message = err
            return False, err

        label = raw_label.strip().upper()
        if not label or any(ch not in LAMPS for ch in label):
            msg = "Label must contain only lamps A, B, C, or D (e.g., CD)."
            self.last_message = msg
            return False, msg

        # Deduplicate letters while preserving order
        clean_label = "".join(dict.fromkeys(label))
        ok, path, msg = self.bst.insert(key, clean_label)
        self.last_search_path = path
        self.last_search_found = not ok  # duplicate already existed
        if ok:
            self.newly_inserted_key = key
        self.refresh_level_order()
        self.last_message = f"[Manual Insert] Path: {' → '.join(map(str, path))} | {msg}"
        return ok, self.last_message

    def lamps_status_line(self) -> str:
        return "  ".join(f"{lamp}:{'ON' if lamp in self.lit else 'OFF'}" for lamp in LAMPS)