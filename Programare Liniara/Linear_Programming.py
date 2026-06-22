import tkinter as tk
from tkinter import ttk, messagebox
from fractions import Fraction
import copy

class SimplexSolver:
    def __init__(self, A, B, C, basis, is_max=False):
        self.initial_A = [[Fraction(x) for x in row] for row in A]
        self.initial_B = [Fraction(x) for x in B]
        self.initial_C = [Fraction(x) for x in C]
        self.initial_basis = list(basis)
        self.is_max = is_max
        self.var_names = ["x1", "x2", "x3", "y1", "y2", "z1", "z2"]
        self.reset()
        
    def reset(self):
        self.A = copy.deepcopy(self.initial_A)
        self.B = list(self.initial_B)
        self.C = list(self.initial_C)
        self.basis = list(self.initial_basis)
        self.rows = len(self.A)
        self.cols = len(self.A[0])
        self.iteration = 0
        self.history = []
        self.status = "running"
        self.z = Fraction(0)
        self.calculate_z()
        self.record_state(None, None)

    def calculate_z(self):
        self.z = Fraction(0)
        for i in range(self.rows):
            self.z += self.C[self.basis[i]] * self.B[i]

    def get_delta(self, j):
        zj = Fraction(0)
        for i in range(self.rows):
            zj += self.C[self.basis[i]] * self.A[i][j]
        return self.C[j] - zj

    def record_state(self, pivot_row, pivot_col):
        state = {
            'iteration': self.iteration,
            'A': copy.deepcopy(self.A),
            'B': list(self.B),
            'C': list(self.C),
            'basis': list(self.basis),
            'z': self.z,
            'deltas': [self.get_delta(j) for j in range(self.cols)],
            'pivot_row': pivot_row,
            'pivot_col': pivot_col,
            'entering_var': self.var_names[pivot_col] if pivot_col is not None else None,
            'leaving_var': self.var_names[self.basis[pivot_row]] if pivot_row is not None else None,
            'status': self.status
        }
        self.history.append(state)

    def step(self):
        if self.status != "running":
            return False
            
        if self.iteration >= 10:
            self.status = "max_iterations"
            self.history[-1]['status'] = "max_iterations"
            return False

        pivot_col = -1
        if self.is_max:
            max_delta = Fraction(0)
            for j in range(self.cols):
                d = self.get_delta(j)
                if d > 0 and (pivot_col == -1 or d > max_delta):
                    max_delta = d
                    pivot_col = j
        else:
            min_delta = Fraction(0)
            for j in range(self.cols):
                d = self.get_delta(j)
                if d < 0 and (pivot_col == -1 or d < min_delta):
                    min_delta = d
                    pivot_col = j

        if pivot_col == -1:
            self.status = "optimal"
            self.history[-1]['status'] = "optimal"
            return False

        pivot_row = -1
        min_ratio = None
        for i in range(self.rows):
            val = self.A[i][pivot_col]
            if val > 0:
                ratio = self.B[i] / val
                if min_ratio is None or ratio < min_ratio:
                    min_ratio = ratio
                    pivot_row = i

        if pivot_row == -1:
            self.status = "unbounded"
            self.history[-1]['status'] = "unbounded"
            self.history[-1]['pivot_col'] = pivot_col
            return False

        self.history[-1]['pivot_row'] = pivot_row
        self.history[-1]['pivot_col'] = pivot_col
        self.history[-1]['entering_var'] = self.var_names[pivot_col]
        self.history[-1]['leaving_var'] = self.var_names[self.basis[pivot_row]]

        p_val = self.A[pivot_row][pivot_col]
        for j in range(self.cols):
            self.A[pivot_row][j] /= p_val
        self.B[pivot_row] /= p_val

        for i in range(self.rows):
            if i != pivot_row:
                factor = self.A[i][pivot_col]
                for j in range(self.cols):
                    self.A[i][j] -= factor * self.A[pivot_row][j]
                self.B[i] -= factor * self.B[pivot_row]

        self.basis[pivot_row] = pivot_col
        self.calculate_z()
        self.iteration += 1
        
        self.record_state(None, None)
        return True


class ScrollableFrame(tk.Frame):
    def __init__(self, container, bg_color, *args, **kwargs):
        super().__init__(container, *args, **kwargs)
        self.canvas = tk.Canvas(self, bg=bg_color, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg=bg_color)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(
                scrollregion=self.canvas.bbox("all")
            )
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.bind('<Configure>', self._on_canvas_configure)

        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        
        self.canvas.bind("<Enter>", lambda _: self.canvas.bind_all("<MouseWheel>", self._on_mousewheel))
        self.canvas.bind("<Leave>", lambda _: self.canvas.unbind_all("<MouseWheel>"))

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)


class SimplexGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Simplex Visualizer")
        self.root.geometry("1100x750")
        self.root.minsize(950, 650)
        
        # Colors (Minimalist Slate/Zinc Theme)
        self.bg_dark = "#09090b"
        self.bg_card = "#18181b"
        self.border_color = "#27272a"
        self.accent_blue = "#3b82f6"
        self.accent_purple = "#a855f7"
        self.text_light = "#f4f4f5"
        self.text_dark = "#71717a"
        self.highlight_green = "#10b981"
        self.highlight_gold = "#f59e0b"
        self.highlight_red = "#ef4444"
        
        self.root.configure(bg=self.bg_dark)
        
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('.', background=self.bg_dark, foreground=self.text_light)
        self.style.configure('TLabel', background=self.bg_dark, foreground=self.text_light, font=("Segoe UI", 10))
        self.style.configure('TFrame', background=self.bg_dark)
        self.style.configure('Card.TFrame', background=self.bg_card)
        self.style.configure('Vertical.TScrollbar', gripcount=0, background=self.bg_card, troughcolor=self.bg_dark)

        self.solver = None
        
        self._build_layout()
        self.load_default_values()

    def _build_layout(self):
        self.main_pane = tk.PanedWindow(self.root, orient="horizontal", bg=self.bg_dark, bd=0, sashwidth=4)
        self.main_pane.pack(fill="both", expand=True, padx=15, pady=15)
        
        # --- LEFT PANEL: CONFIGURATION ---
        self.left_frame = tk.Frame(self.main_pane, bg=self.bg_dark, width=380)
        self.left_frame.pack_propagate(False)
        self.main_pane.add(self.left_frame, minsize=370)
        
        title_lbl = tk.Label(self.left_frame, text="SIMPLEX CONFIGURATION", font=("Segoe UI Semibold", 13), bg=self.bg_dark, fg=self.accent_blue)
        title_lbl.pack(anchor="w", pady=(0, 15))
        
        self.form_card = tk.Frame(self.left_frame, bg=self.bg_card, bd=1, relief="solid", highlightbackground=self.border_color, highlightcolor=self.border_color, highlightthickness=1)
        self.form_card.pack(fill="both", expand=True, pady=(0, 10))
        
        form_inner = tk.Frame(self.form_card, bg=self.bg_card, padx=15, pady=15)
        form_inner.pack(fill="both", expand=True)
        
        # 1. Mode selection
        mode_frame = tk.Frame(form_inner, bg=self.bg_card)
        mode_frame.pack(fill="x", pady=(0, 15))
        tk.Label(mode_frame, text="Mode:", font=("Segoe UI Semibold", 10), bg=self.bg_card, fg=self.text_light).pack(side="left")
        self.mode_var = tk.StringVar(value="MIN")
        self.mode_dropdown = ttk.Combobox(mode_frame, textvariable=self.mode_var, values=["MIN", "MAX"], width=6, state="readonly")
        self.mode_dropdown.pack(side="left", padx=10)
        
        # 2. Cost function C
        tk.Label(form_inner, text="Objective Coefficients (C):", font=("Segoe UI Semibold", 10), bg=self.bg_card, fg=self.text_light).pack(anchor="w", pady=(0, 5))
        c_frame = tk.Frame(form_inner, bg=self.bg_card)
        c_frame.pack(fill="x", pady=(0, 15))
        self.c_entries = []
        var_names = ["x1", "x2", "x3", "y1", "y2", "z1", "z2"]
        for i, name in enumerate(var_names):
            col_frame = tk.Frame(c_frame, bg=self.bg_card)
            col_frame.pack(side="left", fill="x", expand=True, padx=2)
            tk.Label(col_frame, text=name, font=("Segoe UI", 9), bg=self.bg_card, fg=self.accent_purple).pack()
            entry = tk.Entry(col_frame, width=5, font=("Consolas", 10), bg=self.bg_dark, fg=self.text_light, insertbackground=self.text_light, bd=1, relief="solid", justify="center")
            entry.pack(pady=2)
            self.c_entries.append(entry)

        # 3. Constraints A and B
        tk.Label(form_inner, text="Constraints (A) | Bounds (B):", font=("Segoe UI Semibold", 10), bg=self.bg_card, fg=self.text_light).pack(anchor="w", pady=(0, 5))
        matrix_frame = tk.Frame(form_inner, bg=self.bg_card)
        matrix_frame.pack(fill="x", pady=(0, 15))
        
        self.a_entries = []
        self.b_entries = []
        
        for i in range(3):
            row_frame = tk.Frame(matrix_frame, bg=self.bg_card)
            row_frame.pack(fill="x", pady=2)
            
            tk.Label(row_frame, text=f"R{i+1}:", font=("Segoe UI Semibold", 9), bg=self.bg_card, fg=self.text_dark, width=3).pack(side="left")
            
            a_row = []
            for j in range(7):
                entry = tk.Entry(row_frame, width=5, font=("Consolas", 10), bg=self.bg_dark, fg=self.text_light, insertbackground=self.text_light, bd=1, relief="solid", justify="center")
                entry.pack(side="left", padx=2)
                a_row.append(entry)
            self.a_entries.append(a_row)
            
            tk.Label(row_frame, text="|", font=("Segoe UI", 12), bg=self.bg_card, fg=self.accent_blue, padx=5).pack(side="left")
            
            b_entry = tk.Entry(row_frame, width=6, font=("Consolas", 10), bg=self.bg_dark, fg=self.text_light, insertbackground=self.text_light, bd=1, relief="solid", justify="center")
            b_entry.pack(side="left", padx=2)
            self.b_entries.append(b_entry)

        # 4. Initial Basis
        tk.Label(form_inner, text="Initial Basis (0-6 indices):", font=("Segoe UI Semibold", 10), bg=self.bg_card, fg=self.text_light).pack(anchor="w", pady=(0, 5))
        basis_frame = tk.Frame(form_inner, bg=self.bg_card)
        basis_frame.pack(fill="x", pady=(0, 15))
        
        self.basis_entry = tk.Entry(basis_frame, font=("Consolas", 10), bg=self.bg_dark, fg=self.text_light, insertbackground=self.text_light, bd=1, relief="solid", width=15)
        self.basis_entry.pack(side="left")

        # Action Buttons
        btn_opts_frame = tk.Frame(form_inner, bg=self.bg_card)
        btn_opts_frame.pack(fill="x", pady=(10, 0))
        
        self.btn_default = tk.Button(btn_opts_frame, text="Load Default", command=self.load_default_values, bg=self.bg_dark, fg=self.accent_blue, activebackground=self.bg_card, activeforeground=self.accent_blue, font=("Segoe UI Semibold", 9), bd=1, relief="solid", cursor="hand2")
        self.btn_default.pack(side="left", fill="x", expand=True, padx=(0, 5))
        
        self.btn_clear = tk.Button(btn_opts_frame, text="Clear", command=self.clear_all, bg=self.bg_dark, fg=self.highlight_red, activebackground=self.bg_card, activeforeground=self.highlight_red, font=("Segoe UI Semibold", 9), bd=1, relief="solid", cursor="hand2")
        self.btn_clear.pack(side="left", fill="x", expand=True, padx=(5, 0))
        
        # Solver Control Panel (Minimalist Layout)
        self.control_frame = tk.Frame(self.left_frame, bg=self.bg_dark)
        self.control_frame.pack(fill="x", pady=(10, 0))
        
        self.btn_init = tk.Button(self.control_frame, text="Initialize", command=self.initialize_simplex, bg=self.accent_blue, fg=self.text_light, activebackground=self.accent_purple, activeforeground=self.text_light, font=("Segoe UI Semibold", 10), bd=0, pady=8, cursor="hand2")
        self.btn_init.pack(fill="x", pady=2)
        
        step_btns_frame = tk.Frame(self.control_frame, bg=self.bg_dark)
        step_btns_frame.pack(fill="x", pady=2)
        
        self.btn_step = tk.Button(step_btns_frame, text="Next Step", command=self.simplex_step, state="disabled", bg=self.bg_card, fg=self.text_light, disabledforeground=self.text_dark, activebackground=self.bg_dark, activeforeground=self.accent_blue, font=("Segoe UI Semibold", 10), bd=1, relief="solid", pady=6, cursor="hand2")
        self.btn_step.pack(side="left", fill="x", expand=True, padx=(0, 3))
        
        self.btn_solve = tk.Button(step_btns_frame, text="Solve All", command=self.simplex_solve_all, state="disabled", bg=self.bg_card, fg=self.text_light, disabledforeground=self.text_dark, activebackground=self.bg_dark, activeforeground=self.highlight_green, font=("Segoe UI Semibold", 10), bd=1, relief="solid", pady=6, cursor="hand2")
        self.btn_solve.pack(side="left", fill="x", expand=True, padx=(3, 0))
        
        self.btn_reset = tk.Button(self.control_frame, text="Reset", command=self.reset_calculation, state="disabled", bg=self.bg_card, fg=self.highlight_gold, disabledforeground=self.text_dark, activebackground=self.bg_dark, activeforeground=self.highlight_gold, font=("Segoe UI Semibold", 10), bd=1, relief="solid", pady=6, cursor="hand2")
        self.btn_reset.pack(fill="x", pady=2)

        # --- RIGHT PANEL: VISUALIZATION ---
        self.right_frame = tk.Frame(self.main_pane, bg=self.bg_dark)
        self.main_pane.add(self.right_frame, minsize=500)
        
        viz_title_frame = tk.Frame(self.right_frame, bg=self.bg_dark)
        viz_title_frame.pack(fill="x", pady=(0, 15))
        
        tk.Label(viz_title_frame, text="SIMPLEX TABLEAU STEPS", font=("Segoe UI Semibold", 13), bg=self.bg_dark, fg=self.accent_purple).pack(side="left")
        
        self.status_indicator = tk.Label(viz_title_frame, text="Uninitialized", font=("Segoe UI Semibold", 9), bg=self.bg_card, fg=self.text_dark, padx=8, pady=2, bd=1, relief="solid", highlightbackground=self.border_color)
        self.status_indicator.pack(side="right", padx=5)
        
        self.scroll_frame = ScrollableFrame(self.right_frame, self.bg_dark)
        self.scroll_frame.pack(fill="both", expand=True)
        
        self.info_lbl = tk.Label(self.scroll_frame.scrollable_frame, text="Configure the parameters on the left and click 'Initialize' to start.", font=("Segoe UI Italic", 11), bg=self.bg_dark, fg=self.text_dark, pady=120)
        self.info_lbl.pack(fill="both", expand=True)

    def load_default_values(self):
        c_vals = [5, -2, -1, 0, 0, 100, 100]
        for entry, val in zip(self.c_entries, c_vals):
            entry.delete(0, tk.END)
            entry.insert(0, str(val))
            
        a_vals = [
            [6, 2, -3, 1, 0, 0, 0],
            [1, 3, 2, 0, 0, 1, 0],
            [2, -1, 4, 0, -1, 0, 1]
        ]
        for i in range(3):
            for j in range(7):
                self.a_entries[i][j].delete(0, tk.END)
                self.a_entries[i][j].insert(0, str(a_vals[i][j]))
                
        b_vals = [6, 12, 4]
        for entry, val in zip(self.b_entries, b_vals):
            entry.delete(0, tk.END)
            entry.insert(0, str(val))
            
        self.basis_entry.delete(0, tk.END)
        self.basis_entry.insert(0, "3, 5, 6")
        self.mode_var.set("MIN")

    def clear_all(self):
        for entry in self.c_entries:
            entry.delete(0, tk.END)
        for i in range(3):
            for j in range(7):
                self.a_entries[i][j].delete(0, tk.END)
            self.b_entries[i].delete(0, tk.END)
        self.basis_entry.delete(0, tk.END)

    def parse_inputs(self):
        try:
            C = []
            for entry in self.c_entries:
                val = entry.get().strip()
                C.append(Fraction(val) if val else Fraction(0))
                
            A = []
            for i in range(3):
                row = []
                for j in range(7):
                    val = self.a_entries[i][j].get().strip()
                    row.append(Fraction(val) if val else Fraction(0))
                A.append(row)
                
            B = []
            for entry in self.b_entries:
                val = entry.get().strip()
                B.append(Fraction(val) if val else Fraction(0))
                
            basis_str = self.basis_entry.get().strip()
            if not basis_str:
                raise ValueError("Initial basis is empty.")
            basis = [int(idx.strip()) for idx in basis_str.split(",")]
            if len(basis) != 3:
                raise ValueError("Basis must contain exactly 3 indices.")
            for idx in basis:
                if idx < 0 or idx > 6:
                    raise ValueError("Basis indices must be between 0 and 6.")
                    
            is_max = (self.mode_var.get() == "MAX")
            return A, B, C, basis, is_max
        except Exception as e:
            messagebox.showerror("Input Error", f"Invalid input values:\n{str(e)}\n\nPlease ensure you use valid integers, decimals, or fractions (e.g. 5, -2.5, 3/4).")
            return None

    def initialize_simplex(self):
        inputs = self.parse_inputs()
        if not inputs:
            return
            
        A, B, C, basis, is_max = inputs
        self.solver = SimplexSolver(A, B, C, basis, is_max)
        
        for child in self.scroll_frame.scrollable_frame.winfo_children():
            child.destroy()
            
        self.info_lbl = None
        self.btn_step.config(state="normal")
        self.btn_solve.config(state="normal")
        self.btn_reset.config(state="normal")
        self.btn_init.config(text="Reinitialize", bg=self.bg_card, fg=self.accent_blue)
        
        self.update_status_indicator("Running", self.accent_blue)
        self.display_state(self.solver.history[0])

    def reset_calculation(self):
        if self.solver:
            self.solver.reset()
            for child in self.scroll_frame.scrollable_frame.winfo_children():
                child.destroy()
            self.btn_step.config(state="normal")
            self.btn_solve.config(state="normal")
            self.update_status_indicator("Running", self.accent_blue)
            self.display_state(self.solver.history[0])

    def update_status_indicator(self, text, color):
        self.status_indicator.config(text=text, fg=color)

    def display_state(self, state):
        step_box = tk.Frame(self.scroll_frame.scrollable_frame, bg=self.bg_card, bd=1, relief="solid", highlightbackground=self.border_color, highlightthickness=1)
        step_box.pack(fill="x", pady=8, padx=5)
        
        header_frame = tk.Frame(step_box, bg=self.bg_card)
        header_frame.pack(fill="x", padx=10, pady=5)
        
        mode_text = "MAX" if self.solver.is_max else "MIN"
        step_title = f"ITERATION {state['iteration']} - Mode: {mode_text}"
        tk.Label(header_frame, text=step_title, font=("Segoe UI Semibold", 11), bg=self.bg_card, fg=self.accent_purple).pack(side="left")
        
        table_container = tk.Frame(step_box, bg=self.bg_card, pady=5)
        table_container.pack(fill="x", padx=10)
        
        col_widths = [8, 8, 10, 2, 10, 10, 10, 10, 10, 10, 10]
        for col_idx, width in enumerate(col_widths):
            table_container.grid_columnconfigure(col_idx, weight=1 if col_idx not in [3] else 0)

        headers = ["cB", "xB", "xB_val", "|", "x1", "x2", "x3", "y1", "y2", "z1", "z2"]
        
        for col_idx, text in enumerate(headers):
            bg = self.bg_dark
            fg = self.accent_blue if col_idx < 3 else (self.text_light if col_idx != 3 else self.accent_blue)
            
            if state['pivot_col'] is not None and col_idx == (4 + state['pivot_col']):
                bg = self.highlight_green
                fg = self.bg_dark
                
            lbl = tk.Label(table_container, text=text, font=("Segoe UI Semibold", 9), bg=bg, fg=fg, width=col_widths[col_idx], relief="solid", bd=1, padx=3, pady=3)
            lbl.grid(row=0, column=col_idx, sticky="nsew")

        for i in range(self.solver.rows):
            basis_var_idx = state['basis'][i]
            cb_val = state['C'][basis_var_idx]
            xb_name = self.solver.var_names[basis_var_idx]
            xb_val = state['B'][i]
            
            row_vals = [
                str(cb_val),
                xb_name,
                str(xb_val),
                "|",
                *[str(state['A'][i][j]) for j in range(self.solver.cols)]
            ]
            
            is_pivot_row = (state['pivot_row'] == i)
            
            for col_idx, val in enumerate(row_vals):
                bg = self.bg_card
                fg = self.text_light
                
                is_pivot_col = (state['pivot_col'] is not None and col_idx == (4 + state['pivot_col']))
                
                if is_pivot_row and is_pivot_col:
                    bg = self.highlight_gold
                    fg = self.bg_dark
                elif is_pivot_row:
                    if col_idx == 1:
                        bg = self.highlight_red
                        fg = self.bg_dark
                    else:
                        bg = "#27272a"
                elif is_pivot_col:
                    bg = "#27272a"
                
                if col_idx == 3:
                    fg = self.accent_blue
                
                lbl = tk.Label(table_container, text=val, font=("Consolas", 9), bg=bg, fg=fg, width=col_widths[col_idx], relief="solid", bd=1, padx=3, pady=3)
                lbl.grid(row=i+1, column=col_idx, sticky="nsew")

        sep_row = self.solver.rows + 1
        for col_idx in range(len(headers)):
            lbl = tk.Label(table_container, text="-"*col_widths[col_idx] if col_idx != 3 else "|", font=("Consolas", 8), bg=self.bg_card, fg=self.text_dark, padx=2, pady=1)
            lbl.grid(row=sep_row, column=col_idx, sticky="nsew")

        z_row_idx = self.solver.rows + 2
        z_row_vals = [
            "Z =",
            str(state['z']),
            "Delta_j",
            "|",
            *[str(state['deltas'][j]) for j in range(self.solver.cols)]
        ]
        
        for col_idx, val in enumerate(z_row_vals):
            bg = self.bg_dark
            fg = self.accent_purple if col_idx < 3 else (self.text_light if col_idx != 3 else self.accent_blue)
            
            is_pivot_col = (state['pivot_col'] is not None and col_idx == (4 + state['pivot_col']))
            if is_pivot_col:
                bg = "#27272a"
            
            lbl = tk.Label(table_container, text=val, font=("Consolas Semibold", 9), bg=bg, fg=fg, width=col_widths[col_idx], relief="solid", bd=1, padx=3, pady=3)
            lbl.grid(row=z_row_idx, column=col_idx, sticky="nsew")

        footer_frame = tk.Frame(step_box, bg=self.bg_card, pady=5)
        footer_frame.pack(fill="x", padx=10, pady=(5, 10))
        
        if state['pivot_row'] is not None and state['pivot_col'] is not None:
            pivot_val = state['A'][state['pivot_row']][state['pivot_col']]
            msg = (f"➔ Next step: Entering variable = {state['entering_var']} (Delta = {state['deltas'][state['pivot_col']]}).\n"
                   f"➔ Leaving variable = {state['leaving_var']} (Min ratio = {state['B'][state['pivot_row']]} / {pivot_val} = {state['B'][state['pivot_row']]/pivot_val}).\n"
                   f"➔ Pivot = {pivot_val} (at intersection of {state['entering_var']} and {state['leaving_var']})")
            tk.Label(footer_frame, text=msg, font=("Segoe UI Italic", 9), bg=self.bg_card, fg=self.highlight_gold, justify="left").pack(anchor="w")
        
        elif state['status'] == "optimal":
            tk.Label(footer_frame, text="✔ OPTIMAL SOLUTION REACHED. All deltas satisfy the optimality condition.", font=("Segoe UI Semibold", 10), bg=self.bg_card, fg=self.highlight_green, justify="left").pack(anchor="w")
            self.display_final_solution(step_box, state)
            
        elif state['status'] == "unbounded":
            msg = f"✖ UNBOUNDED PROBLEM: Entering variable {state['entering_var']} has no positive entries in its column."
            tk.Label(footer_frame, text=msg, font=("Segoe UI Semibold", 10), bg=self.bg_card, fg=self.highlight_red, justify="left").pack(anchor="w")
            self.update_status_indicator("Unbounded", self.highlight_red)
            
        elif state['status'] == "max_iterations":
            tk.Label(footer_frame, text="✖ LIMIT REACHED: Algorithm stopped after 10 iterations.", font=("Segoe UI Semibold", 10), bg=self.bg_card, fg=self.highlight_red, justify="left").pack(anchor="w")
            self.update_status_indicator("Max Iterations", self.highlight_red)
            
        else:
            tk.Label(footer_frame, text="➔ Algorithm continues...", font=("Segoe UI Italic", 9), bg=self.bg_card, fg=self.text_dark).pack(anchor="w")

        self.root.update_idletasks()
        self.scroll_frame.canvas.yview_moveto(1.0)

    def display_final_solution(self, container, state):
        sol_box = tk.Frame(container, bg=self.bg_card, bd=1, relief="solid", highlightbackground=self.highlight_green, highlightthickness=1, padx=15, pady=10)
        sol_box.pack(fill="x", pady=10)
        
        tk.Label(sol_box, text="OPTIMAL SOLUTION", font=("Segoe UI Semibold", 11), bg=self.bg_card, fg=self.highlight_green).pack(anchor="w", pady=(0, 5))
        
        final_sol = [Fraction(0)] * self.solver.cols
        for i in range(self.solver.rows):
            final_sol[state['basis'][i]] = state['B'][i]
            
        sol_text = "Variable values:\n"
        for j in range(self.solver.cols):
            sol_text += f"  • {self.solver.var_names[j]} = {final_sol[j]}"
            if final_sol[j].denominator != 1:
                sol_text += f" (≈ {float(final_sol[j]):.4f})"
            sol_text += "\n"
            
        tk.Label(sol_box, text=sol_text, font=("Consolas", 10), bg=self.bg_card, fg=self.text_light, justify="left").pack(anchor="w", pady=(0, 10))
        
        manual_z = Fraction(0)
        verif_steps = []
        for j in range(self.solver.cols):
            if state['C'][j] != 0:
                prod = state['C'][j] * final_sol[j]
                manual_z += prod
                verif_steps.append(f"({state['C'][j]} * {final_sol[j]})")
                
        verif_str = "Verification:\n  f(sol) = " + " + ".join(verif_steps).replace(" + -", " - ")
        verif_str += f"\n  Calculated value: {manual_z}"
        if manual_z.denominator != 1:
            verif_str += f" (≈ {float(manual_z):.4f})"
        verif_str += f"\n  Table Z value:    {state['z']}"
        
        tk.Label(sol_box, text=verif_str, font=("Consolas", 10), bg=self.bg_card, fg=self.text_light, justify="left").pack(anchor="w")
        self.update_status_indicator("Optimal", self.highlight_green)

    def simplex_step(self):
        if not self.solver or self.solver.status != "running":
            return
            
        success = self.solver.step()
        new_state = self.solver.history[-1]
        self.display_state(new_state)
        
        if self.solver.status != "running":
            self.btn_step.config(state="disabled")
            self.btn_solve.config(state="disabled")

    def simplex_solve_all(self):
        if not self.solver or self.solver.status != "running":
            return
            
        while self.solver.status == "running":
            success = self.solver.step()
            new_state = self.solver.history[-1]
            self.display_state(new_state)
            
        self.btn_step.config(state="disabled")
        self.btn_solve.config(state="disabled")


if __name__ == "__main__":
    root = tk.Tk()
    app = SimplexGUI(root)
    root.mainloop()
