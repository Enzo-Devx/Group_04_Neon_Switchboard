import tkinter as tk
from tkinter import messagebox

from bst import Node, SwitchBST
from game_logic import LAMPS, MAX_MOVES, NeonSwitchboardGame

# Theme palette
BG = "#0B1120"
PANEL = "#111827"
CARD = "#1E293B"
BORDER = "#334155"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
CYAN = "#22D3EE"
AMBER = "#F59E0B"
MAGENTA = "#E879F9"
GREEN = "#34D399"
RED = "#FB7185"


def draw_bst_on_canvas(
    canvas: tk.Canvas,
    tree: SwitchBST,
    search_path: list[int] | None = None,
    special_key: int | None = None,
    new_key: int | None = None,
) -> None:
    """Render BST cleanly using inorder x-spacing (never overlaps, even when skewed)."""
    canvas.delete("all")
    w = max(canvas.winfo_width(), int(canvas["width"]))
    h = max(canvas.winfo_height(), int(canvas["height"]))

    if tree.root is None:
        canvas.create_text(
            w / 2, h / 2, text="(Empty BST)", fill=MUTED, font=("Consolas", 13, "bold")
        )
        return

    search_set = set(search_path or [])
    positions: dict[int, tuple[float, float]] = {}
    inorder_nodes: list[tuple[Node, int]] = []

    def _assign(node: Node | None, depth: int) -> None:
        if node is None:
            return
        _assign(node.left, depth + 1)
        inorder_nodes.append((node, depth))
        _assign(node.right, depth + 1)

    _assign(tree.root, 0)
    count = len(inorder_nodes)
    max_depth = max(d for _, d in inorder_nodes)
    pad_x = 38
    step_x = (w - 2 * pad_x) / max(count - 1, 1) if count > 1 else 0
    step_y = min(64, max(38, (h - 76) / max(max_depth, 1))) if max_depth > 0 else 0
    start_y = 40 if max_depth > 0 else h / 2

    for idx, (node, depth) in enumerate(inorder_nodes):
        x = w / 2 if count == 1 else pad_x + idx * step_x
        y = start_y + depth * step_y
        positions[node.key] = (x, y)

    # Edges along search path
    path_edges = set()
    if search_path and len(search_path) >= 2:
        for i in range(len(search_path) - 1):
            path_edges.add((search_path[i], search_path[i + 1]))

    def _draw_edges(node: Node | None) -> None:
        if node is None:
            return
        x1, y1 = positions[node.key]
        for child in (node.left, node.right):
            if child is not None:
                x2, y2 = positions[child.key]
                on_path = (node.key, child.key) in path_edges
                canvas.create_line(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=CYAN if on_path else "#475569",
                    width=3.5 if on_path else 2,
                )
                _draw_edges(child)

    _draw_edges(tree.root)

    radius = 22
    for node, _ in inorder_nodes:
        x, y = positions[node.key]
        outline = "#64748B"
        fill = "#1E293B"
        width = 2

        if node.key in search_set:
            outline = CYAN
            fill = "#083344"
            width = 3
        if node.key == new_key:
            outline = MAGENTA
            width = 3
        if node.key == special_key:
            outline = AMBER
            fill = "#422006"
            width = 3

        canvas.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=fill,
            outline=outline,
            width=width,
        )
        canvas.create_text(
            x, y - 5, text=str(node.key), fill=TEXT, font=("Consolas", 10, "bold")
        )
        canvas.create_text(
            x, y + 9, text=node.data, fill=CYAN if node.key != special_key else AMBER, font=("Consolas", 8, "bold")
        )

        # Tag root, special, or leaf badge
        if node.key == special_key:
            canvas.create_text(
                x, y - radius - 9, text="★+D", fill=AMBER, font=("Consolas", 8, "bold")
            )
        elif node is tree.root:
            canvas.create_text(
                x, y - radius - 9, text="ROOT", fill=MUTED, font=("Consolas", 7, "bold")
            )


class NeonSwitchboardApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Neon Switchboard — CS213 BST Final Lab (Group 4)")
        self.root.geometry("1180x710")
        self.root.minsize(1020, 640)
        self.root.configure(bg=BG)

        self.game = NeonSwitchboardGame()
        self.hovered_flips: set[str] = set()
        self.hover_note_var = tk.StringVar(value="Hover over a switch to preview lamp flips.")
        self.player_name_var = tk.StringVar(value="Enzo")
        self.manual_id_var = tk.StringVar()
        self.insert_id_var = tk.StringVar()
        self.insert_label_var = tk.StringVar()

        self._build_ui()
        self.root.after(80, self.refresh_ui)

    def _build_ui(self) -> None:
        # Top Header
        header = tk.Frame(self.root, bg=PANEL, padx=14, pady=8, highlightthickness=1, highlightbackground=BORDER)
        header.pack(fill=tk.X, padx=10, pady=(10, 6))

        title_col = tk.Frame(header, bg=PANEL)
        title_col.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(
            title_col,
            text="NEON SWITCHBOARD  •  GROUP 4",
            bg=PANEL,
            fg=CYAN,
            font=("Consolas", 16, "bold"),
        ).pack(anchor="w")
        tk.Label(
            title_col,
            text=(
                "Goal: Turn all 4 lamps (A, B, C, D) ON in 4 moves.  "
                "Rule 1: After Move 1, switch 47 (CD) joins the BST.  "
                "Rule 2: 2nd switch in level order also flips D once (cancels if D is on its label)."
            ),
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 9),
        ).pack(anchor="w")

        player_col = tk.Frame(header, bg=PANEL)
        player_col.pack(side=tk.RIGHT)
        tk.Label(player_col, text="Player:", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(side=tk.LEFT, padx=(0, 4))
        tk.Entry(
            player_col,
            textvariable=self.player_name_var,
            width=14,
            bg=CARD,
            fg=TEXT,
            insertbackground=CYAN,
            relief="flat",
            font=("Segoe UI", 10),
        ).pack(side=tk.LEFT, padx=(0, 8), ipady=3)
        tk.Button(
            player_col,
            text="Start / Replay",
            command=self.on_replay,
            bg=CYAN,
            fg="#0B1120",
            activebackground="#67E8F9",
            relief="flat",
            padx=10,
            pady=4,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT)

        # Main 2-column body
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        body.columnconfigure(0, weight=0)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        # LEFT COLUMN: Controls, Lamps, Switches
        left = tk.Frame(body, bg=PANEL, width=410, padx=12, pady=10, highlightthickness=1, highlightbackground=BORDER)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left.grid_propagate(False)

        self.stats_var = tk.StringVar()
        tk.Label(
            left,
            textvariable=self.stats_var,
            bg=CARD,
            fg=TEXT,
            font=("Consolas", 10, "bold"),
            pady=7,
        ).pack(fill=tk.X, pady=(0, 8))

        # Lamp Canvas
        tk.Label(left, text="LAMP ARRAY (hover switch to preview)", bg=PANEL, fg=MUTED, font=("Consolas", 8, "bold")).pack(anchor="w")
        self.lamp_canvas = tk.Canvas(left, width=380, height=96, bg="#0F172A", highlightthickness=1, highlightbackground=BORDER)
        self.lamp_canvas.pack(fill=tk.X, pady=(3, 4))

        tk.Label(
            left,
            textvariable=self.hover_note_var,
            bg=PANEL,
            fg=CYAN,
            font=("Segoe UI", 8),
            wraplength=380,
            justify="left",
        ).pack(anchor="w", pady=(0, 8))

        # 3rd Gameplay Change: D-Shield
        shield_frame = tk.Frame(left, bg=PANEL)
        shield_frame.pack(fill=tk.X, pady=(0, 8))
        self.shield_btn = tk.Button(
            shield_frame,
            text="Arm D-Shield (1 left)",
            command=self.on_toggle_shield,
            bg="#312E81",
            fg=TEXT,
            activebackground="#4338CA",
            relief="flat",
            padx=10,
            pady=5,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        )
        self.shield_btn.pack(side=tk.LEFT)
        tk.Label(
            shield_frame,
            text="Blocks extra +D flip once/game",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 8),
        ).pack(side=tk.LEFT, padx=8)

        # Switches Grid (built dynamically from BST level order)
        tk.Label(
            left,
            text="ACTIVE SWITCHES (BST level order • click to flip)",
            bg=PANEL,
            fg=MUTED,
            font=("Consolas", 8, "bold"),
        ).pack(anchor="w")
        self.switches_frame = tk.Frame(left, bg=PANEL)
        self.switches_frame.pack(fill=tk.X, pady=(4, 10))

        # Manual ID Input (to test invalid/missing/blank/removed IDs)
        tk.Label(
            left,
            text="CONTROLS: Enter ID to press or search (test invalid/missing IDs)",
            bg=PANEL,
            fg=MUTED,
            font=("Consolas", 8, "bold"),
        ).pack(anchor="w")
        manual_row = tk.Frame(left, bg=PANEL)
        manual_row.pack(fill=tk.X, pady=(4, 8))
        entry = tk.Entry(
            manual_row,
            textvariable=self.manual_id_var,
            bg=CARD,
            fg=TEXT,
            insertbackground=CYAN,
            relief="flat",
            font=("Consolas", 11),
            width=12,
        )
        entry.pack(side=tk.LEFT, ipady=4, padx=(0, 6))
        entry.bind("<Return>", lambda _e: self.on_press_manual())

        tk.Button(
            manual_row,
            text="Press ID",
            command=self.on_press_manual,
            bg=GREEN,
            fg="#064E3B",
            relief="flat",
            padx=10,
            pady=4,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 6))

        tk.Button(
            manual_row,
            text="Search Only",
            command=self.on_search_only,
            bg=CARD,
            fg=CYAN,
            relief="flat",
            padx=10,
            pady=4,
            font=("Segoe UI", 9, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT)

        # Turn Event History
        tk.Label(left, text="TURN LOG", bg=PANEL, fg=MUTED, font=("Consolas", 8, "bold")).pack(anchor="w", pady=(6, 2))
        self.log_box = tk.Text(
            left,
            height=9,
            bg="#0F172A",
            fg=TEXT,
            font=("Consolas", 8),
            wrap=tk.WORD,
            relief="flat",
            padx=6,
            pady=6,
            state=tk.DISABLED,
        )
        self.log_box.pack(fill=tk.BOTH, expand=True)

        # RIGHT COLUMN: Live BST Canvas, Report, Traversals, Admin/AVL tools
        right = tk.Frame(body, bg=PANEL, padx=12, pady=10, highlightthickness=1, highlightbackground=BORDER)
        right.grid(row=0, column=1, sticky="nsew")

        canvas_header = tk.Frame(right, bg=PANEL)
        canvas_header.pack(fill=tk.X)
        tk.Label(
            canvas_header,
            text="LIVE BST VIEW  (Cyan = search path  •  Amber = ★+D special  •  Magenta = inserted)",
            bg=PANEL,
            fg=MUTED,
            font=("Consolas", 8, "bold"),
        ).pack(side=tk.LEFT)

        self.tree_canvas = tk.Canvas(
            right,
            width=700,
            height=290,
            bg="#0F172A",
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        self.tree_canvas.pack(fill=tk.BOTH, expand=True, pady=(4, 8))
        self.tree_canvas.bind("<Configure>", lambda _e: self._redraw_tree())

        # Tree Report Strip
        self.report_var = tk.StringVar()
        tk.Label(
            right,
            textvariable=self.report_var,
            bg=CARD,
            fg=CYAN,
            font=("Consolas", 10, "bold"),
            pady=6,
        ).pack(fill=tk.X, pady=(0, 6))

        # 4 Traversals
        trav_frame = tk.Frame(right, bg="#0F172A", padx=10, pady=8, highlightthickness=1, highlightbackground=BORDER)
        trav_frame.pack(fill=tk.X, pady=(0, 8))
        self.preorder_var = tk.StringVar()
        self.inorder_var = tk.StringVar()
        self.postorder_var = tk.StringVar()
        self.level_var = tk.StringVar()
        for var, color in (
            (self.preorder_var, TEXT),
            (self.inorder_var, TEXT),
            (self.postorder_var, TEXT),
            (self.level_var, AMBER),
        ):
            tk.Label(trav_frame, textvariable=var, bg="#0F172A", fg=color, font=("Consolas", 9), anchor="w").pack(fill=tk.X)

        # Last Message Banner
        self.status_var = tk.StringVar()
        tk.Label(
            right,
            textvariable=self.status_var,
            bg="#172554",
            fg=TEXT,
            font=("Segoe UI", 9),
            wraplength=690,
            justify="left",
            padx=10,
            pady=6,
        ).pack(fill=tk.X, pady=(0, 8))

        # Demo Controls: Manual Insert (duplicate test) + AVL Repair Preview
        demo_row = tk.Frame(right, bg=PANEL)
        demo_row.pack(fill=tk.X)

        tk.Label(demo_row, text="Test Insert ID:", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side=tk.LEFT)
        tk.Entry(demo_row, textvariable=self.insert_id_var, width=6, bg=CARD, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Consolas", 9)).pack(side=tk.LEFT, padx=(4, 6), ipady=2)
        tk.Label(demo_row, text="Label:", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side=tk.LEFT)
        tk.Entry(demo_row, textvariable=self.insert_label_var, width=6, bg=CARD, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Consolas", 9)).pack(side=tk.LEFT, padx=(4, 6), ipady=2)
        tk.Button(
            demo_row,
            text="Insert into BST",
            command=self.on_manual_insert,
            bg="#6D28D9",
            fg=TEXT,
            relief="flat",
            padx=9,
            pady=3,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        ).pack(side=tk.LEFT, padx=(0, 12))

        tk.Button(
            demo_row,
            text="AVL Repair Preview",
            command=self.open_avl_inspector,
            bg=AMBER,
            fg="#0B1120",
            relief="flat",
            padx=10,
            pady=3,
            font=("Segoe UI", 8, "bold"),
            cursor="hand2",
        ).pack(side=tk.RIGHT)

    # --- UI Drawing & Refresh ---

    def _redraw_lamps(self) -> None:
        c = self.lamp_canvas
        c.delete("all")
        w = max(c.winfo_width(), 380)
        step = w / 4
        for idx, lamp in enumerate(LAMPS):
            cx = step * idx + step / 2
            cy = 48
            is_on = lamp in self.game.lit
            will_flip = lamp in self.hovered_flips

            ring_color = GREEN if (will_flip and not is_on) else (RED if (will_flip and is_on) else BORDER)
            fill = "#FACC15" if is_on else "#1E293B"
            text_color = "#0B1120" if is_on else MUTED

            if will_flip:
                c.create_oval(cx - 32, cy - 32, cx + 32, cy + 32, outline=ring_color, width=3)
            c.create_oval(cx - 25, cy - 25, cx + 25, cy + 25, fill=fill, outline="#FEF08A" if is_on else "#475569", width=2)
            c.create_text(cx, cy, text=lamp, fill=text_color, font=("Consolas", 14, "bold"))
            state_lbl = "ON" if is_on else "OFF"
            c.create_text(cx, cy + 37, text=state_lbl, fill="#FDE047" if is_on else MUTED, font=("Consolas", 8, "bold"))

    def _redraw_tree(self) -> None:
        draw_bst_on_canvas(
            self.tree_canvas,
            self.game.bst,
            search_path=self.game.last_search_path,
            special_key=self.game.get_special_switch_key(),
            new_key=self.game.newly_inserted_key,
        )

    def _rebuild_switch_buttons(self) -> None:
        for w in self.switches_frame.winfo_children():
            w.destroy()

        special_key = self.game.get_special_switch_key()
        for idx, (key, label) in enumerate(self.game.current_level_order):
            is_special = key == special_key
            text = f"{key}: {label}" + ("  ★+D" if is_special else "")
            bg_col = "#78350F" if is_special else CARD
            fg_col = "#FEF3C7" if is_special else TEXT
            btn = tk.Button(
                self.switches_frame,
                text=text,
                width=14,
                bg=bg_col,
                fg=fg_col,
                activebackground=AMBER if is_special else CYAN,
                activeforeground="#0B1120",
                relief="flat",
                pady=6,
                font=("Consolas", 9, "bold"),
                cursor="hand2",
                command=lambda k=key: self.on_press_switch(k),
            )
            btn.bind("<Enter>", lambda _e, k=key: self.on_hover_switch(k))
            btn.bind("<Leave>", lambda _e: self.on_hover_leave())
            btn.grid(row=idx // 3, column=idx % 3, padx=3, pady=3, sticky="ew")
        for c in range(3):
            self.switches_frame.columnconfigure(c, weight=1)

    def refresh_ui(self) -> None:
        g = self.game
        moves_left = max(0, MAX_MOVES - g.move_count)
        self.stats_var.set(
            f"Move: {g.move_count}/{MAX_MOVES} ({moves_left} left)   •   "
            f"Lit: {len(g.lit)}/4   •   Score: {g.score}"
        )

        # D-Shield button state
        if not g.d_shield_available:
            self.shield_btn.config(text="D-Shield Used", bg="#334155", fg=MUTED, state=tk.DISABLED)
        elif g.d_shield_armed:
            self.shield_btn.config(text="D-Shield: ARMED ✓", bg=GREEN, fg="#064E3B", state=tk.NORMAL)
        else:
            self.shield_btn.config(text="Arm D-Shield (1 left)", bg="#312E81", fg=TEXT, state=tk.NORMAL)

        # Tree report
        rep = g.bst.report()
        bal_txt = "YES" if rep["balanced"] else "NO (imbalanced!)"
        self.report_var.set(
            f"Min: {rep['min']}   |   Max: {rep['max']}   |   Height: {rep['height']}   |   "
            f"Root BF: {rep['root_bf']:+d}   |   Nodes: {rep['count']}   |   AVL Balanced: {bal_txt}"
        )

        # 4 Traversals
        fmt = lambda items: ", ".join(str(k) for k, _ in items) if items else "(empty)"
        special_key = g.get_special_switch_key()
        self.preorder_var.set(f"Preorder   (R-L-Rt): {fmt(g.bst.preorder())}")
        self.inorder_var.set(f"Inorder    (L-R-Rt): {fmt(g.bst.inorder())}")
        self.postorder_var.set(f"Postorder  (L-Rt-R): {fmt(g.bst.postorder())}")
        self.level_var.set(
            f"Level ord (BFS/2nd): {fmt(g.current_level_order)}"
            + (f"   [Special +D: {special_key}]" if special_key is not None else "")
        )

        self.status_var.set(g.last_message)

        # Log text
        self.log_box.config(state=tk.NORMAL)
        self.log_box.delete("1.0", tk.END)
        for line in g.history:
            self.log_box.insert(tk.END, line + "\n\n")
        self.log_box.see(tk.END)
        self.log_box.config(state=tk.DISABLED)

        self._rebuild_switch_buttons()
        self._redraw_lamps()
        self._redraw_tree()

    # --- Event Handlers ---

    def on_hover_switch(self, key: int) -> None:
        preview = self.game.preview_switch(key)
        if preview is None:
            return
        flips, note = preview
        self.hovered_flips = flips
        self.hover_note_var.set(f"Preview {key}: {note}")
        self._redraw_lamps()

    def on_hover_leave(self) -> None:
        self.hovered_flips = set()
        self.hover_note_var.set("Hover over a switch to preview lamp flips.")
        self._redraw_lamps()

    def on_toggle_shield(self) -> None:
        self.game.toggle_d_shield()
        self.refresh_ui()

    def on_press_switch(self, key: int) -> None:
        self.hovered_flips = set()
        self.game.take_move(str(key))
        self.refresh_ui()
        if self.game.game_over:
            self._show_summary_modal()

    def on_press_manual(self) -> None:
        raw = self.manual_id_var.get()
        self.manual_id_var.set("")
        self.hovered_flips = set()
        self.game.take_move(raw)
        self.refresh_ui()
        if self.game.game_over:
            self._show_summary_modal()

    def on_search_only(self) -> None:
        raw = self.manual_id_var.get()
        self.game.search_only(raw)
        self.refresh_ui()

    def on_manual_insert(self) -> None:
        raw_id = self.insert_id_var.get()
        raw_label = self.insert_label_var.get()
        ok, _ = self.game.manual_insert(raw_id, raw_label)
        if ok:
            self.insert_id_var.set("")
            self.insert_label_var.set("")
        self.refresh_ui()

    def on_replay(self) -> None:
        self.hovered_flips = set()
        self.game.reset(self.player_name_var.get())
        self.refresh_ui()

    def _show_summary_modal(self) -> None:
        win = self.game.won
        title = "YOU WIN!" if win else "CIRCUIT INCOMPLETE"
        accent = GREEN if win else RED
        modal = tk.Toplevel(self.root)
        modal.title(title)
        modal.configure(bg=PANEL)
        modal.geometry("420x250")
        modal.transient(self.root)
        modal.grab_set()

        tk.Label(modal, text=title, bg=PANEL, fg=accent, font=("Consolas", 20, "bold")).pack(pady=(18, 6))
        tk.Label(
            modal,
            text=(
                f"Player: {self.game.player_name}\n"
                f"Lamps: {self.game.lamps_status_line()}\n"
                f"Final Score: {self.game.score}\n"
                f"Total Search Comparisons: {self.game.total_comparisons}\n"
                f"D-Shield Unused: {'Yes' if self.game.d_shield_available else 'No'}"
            ),
            bg=PANEL,
            fg=TEXT,
            font=("Consolas", 10),
            justify="center",
        ).pack(pady=8)

        btn_row = tk.Frame(modal, bg=PANEL)
        btn_row.pack(pady=14)
        tk.Button(
            btn_row,
            text="Replay (Reset BST)",
            command=lambda: (modal.destroy(), self.on_replay()),
            bg=CYAN,
            fg="#0B1120",
            relief="flat",
            padx=12,
            pady=6,
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT, padx=6)
        tk.Button(
            btn_row,
            text="Inspect Final Tree",
            command=modal.destroy,
            bg=CARD,
            fg=TEXT,
            relief="flat",
            padx=12,
            pady=6,
            font=("Segoe UI", 9),
        ).pack(side=tk.LEFT, padx=6)

    def open_avl_inspector(self) -> None:
        """Non-destructive Before/After AVL rotation preview (live tree OR skewed 40→50→60 demo)."""
        popup = tk.Toplevel(self.root)
        popup.title("AVL Repair Inspector")
        popup.configure(bg=PANEL)
        popup.geometry("820x470")
        popup.transient(self.root)

        def _render_pair(source_tree: SwitchBST, label_text: str) -> None:
            before_tree = source_tree.clone()
            after_tree = source_tree.clone()
            before_in = [k for k, _ in before_tree.inorder()]
            before_rep = before_tree.report()
            rot_logs = after_tree.repair_avl()
            after_in = [k for k, _ in after_tree.inorder()]
            after_rep = after_tree.report()

            header_var.set(label_text)
            draw_bst_on_canvas(c_before, before_tree)
            draw_bst_on_canvas(c_after, after_tree)
            before_info.set(
                f"Height: {before_rep['height']} | Root BF: {before_rep['root_bf']:+d} | "
                f"Inorder: {before_in}"
            )
            after_info.set(
                f"Height: {after_rep['height']} | Root BF: {after_rep['root_bf']:+d} | "
                f"Inorder: {after_in} (Same? {before_in == after_in})"
            )
            log_var.set("Rotations: " + "  |  ".join(rot_logs))

        header_var = tk.StringVar()
        tk.Label(popup, textvariable=header_var, bg=PANEL, fg=CYAN, font=("Consolas", 11, "bold")).pack(pady=(10, 4))

        canvases = tk.Frame(popup, bg=PANEL)
        canvases.pack(fill=tk.BOTH, expand=True, padx=12)
        left_box = tk.Frame(canvases, bg=PANEL)
        left_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))
        right_box = tk.Frame(canvases, bg=PANEL)
        right_box.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 0))

        tk.Label(left_box, text="BEFORE", bg=PANEL, fg=RED, font=("Consolas", 9, "bold")).pack()
        c_before = tk.Canvas(left_box, width=380, height=250, bg="#0F172A", highlightthickness=1, highlightbackground=BORDER)
        c_before.pack(fill=tk.BOTH, expand=True, pady=4)
        before_info = tk.StringVar()
        tk.Label(left_box, textvariable=before_info, bg=PANEL, fg=TEXT, font=("Consolas", 8), wraplength=380).pack()

        tk.Label(right_box, text="AFTER AVL REPAIR", bg=PANEL, fg=GREEN, font=("Consolas", 9, "bold")).pack()
        c_after = tk.Canvas(right_box, width=380, height=250, bg="#0F172A", highlightthickness=1, highlightbackground=BORDER)
        c_after.pack(fill=tk.BOTH, expand=True, pady=4)
        after_info = tk.StringVar()
        tk.Label(right_box, textvariable=after_info, bg=PANEL, fg=TEXT, font=("Consolas", 8), wraplength=380).pack()

        log_var = tk.StringVar()
        tk.Label(popup, textvariable=log_var, bg=CARD, fg=AMBER, font=("Consolas", 9), wraplength=780, pady=6, padx=8).pack(fill=tk.X, padx=12, pady=8)

        btn_row = tk.Frame(popup, bg=PANEL)
        btn_row.pack(pady=(0, 10))
        tk.Button(
            btn_row,
            text="Inspect Live Game Tree",
            command=lambda: _render_pair(self.game.bst, "Inspecting Live Game Tree (non-destructive preview)"),
            bg=CARD,
            fg=TEXT,
            relief="flat",
            padx=10,
            pady=4,
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT, padx=5)

        def _load_skewed() -> None:
            demo = SwitchBST()
            for k, lbl in ((40, "AB"), (50, "AC"), (60, "AD")):
                demo.insert(k, lbl)
            _render_pair(demo, "Skewed Demo (40 → 50 → 60, RR Imbalance)")

        tk.Button(
            btn_row,
            text="Demo Skewed (40→50→60)",
            command=_load_skewed,
            bg=AMBER,
            fg="#0B1120",
            relief="flat",
            padx=10,
            pady=4,
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT, padx=5)

        def _apply_live() -> None:
            logs = self.game.bst.repair_avl()
            self.game.refresh_level_order()
            self.game.last_message = "[AVL Repair Applied] " + " | ".join(logs)
            self.refresh_ui()
            messagebox.showinfo("AVL Repair Applied", self.game.last_message, parent=popup)
            _render_pair(self.game.bst, "Live Game Tree (After Repair)")

        tk.Button(
            btn_row,
            text="Apply Repair to Live Tree",
            command=_apply_live,
            bg=GREEN,
            fg="#064E3B",
            relief="flat",
            padx=10,
            pady=4,
            font=("Segoe UI", 9, "bold"),
        ).pack(side=tk.LEFT, padx=5)

        popup.after(60, lambda: _render_pair(self.game.bst, "Inspecting Live Game Tree (non-destructive preview)"))


def main() -> None:
    root = tk.Tk()
    NeonSwitchboardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()