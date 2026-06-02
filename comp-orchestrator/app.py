from __future__ import annotations

import argparse
import queue
import threading
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from bridge_server import BridgeServer, BridgeState
from workbook_io import DEFAULT_SHEET, DEFAULT_WORKBOOK, WorkbookRow, read_card_rows, workbook_sheet_names, write_results


ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "outputs"
EXTENSION_DIR = ROOT / "cardladder-autocomp" / "extension"

DISPLAY_COLUMNS = (
    "excel_row",
    "cert_number",
    "grader",
    "card_title",
    "card_ladder_value",
    "card_ladder_comps_average",
    "alt_value",
    "cy_value",
    "best_company",
    "estimated_payout",
    "status",
)

HEADINGS = {
    "excel_row": "Row",
    "cert_number": "Cert #",
    "grader": "Co.",
    "card_title": "Card",
    "card_ladder_value": "Card Ladder",
    "card_ladder_comps_average": "Comps",
    "alt_value": "ALT",
    "cy_value": "CY",
    "best_company": "Best Company",
    "estimated_payout": "Est. Payout",
    "status": "Status",
}

COLUMN_WIDTHS = {
    "excel_row": 52,
    "cert_number": 110,
    "grader": 54,
    "card_title": 380,
    "card_ladder_value": 100,
    "card_ladder_comps_average": 100,
    "alt_value": 86,
    "cy_value": 86,
    "best_company": 130,
    "estimated_payout": 100,
    "status": 150,
}

PAYOUT_RATES = {
    "Arena Club": 0.82,
    "Courtyard": 0.78,
    "ALT": 0.76,
}


class CompOrchestratorApp(tk.Tk):
    def __init__(self, initial_workbook: Path | None = None, initial_sheet: str | None = None) -> None:
        super().__init__()
        self.title("Auto Comp - Comp Console")
        self.geometry("1320x760")
        self.minsize(1080, 620)

        self.workbook_path = tk.StringVar(value=str(initial_workbook or DEFAULT_WORKBOOK))
        self.sheet_name = tk.StringVar(value=initial_sheet or DEFAULT_SHEET)
        self.summary_var = tk.StringVar(value="Load a workbook to begin.")
        self.status_var = tk.StringVar(value="Desktop bridge starting...")
        self.events: queue.Queue[str] = queue.Queue()

        self.state = BridgeState()
        self.state.on_update = lambda: self.events.put("refresh")
        self.bridge = BridgeServer(self.state)
        self.bridge.start()

        self._build_ui()
        self._load_sheet_names()
        self._poll_events()
        self.status_var.set("Bridge running at http://127.0.0.1:8765")

    def _build_ui(self) -> None:
        palette = {
            "bg": "#eef1f4",
            "header": "#17212b",
            "header_text": "#f8fafc",
            "panel": "#ffffff",
            "muted": "#64748b",
            "line": "#cbd5e1",
            "button": "#2563eb",
            "button_hover": "#1d4ed8",
            "button_text": "#ffffff",
            "soft_button": "#f8fafc",
            "soft_hover": "#e2e8f0",
            "text": "#0f172a",
        }
        self.configure(bg=palette["bg"])
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10))
        style.configure("App.TFrame", background=palette["bg"])
        style.configure("Panel.TFrame", background=palette["panel"])
        style.configure("Header.TFrame", background=palette["header"])
        style.configure("HeaderTitle.TLabel", background=palette["header"], foreground=palette["header_text"], font=("Segoe UI Semibold", 20))
        style.configure("HeaderSub.TLabel", background=palette["header"], foreground="#cbd5e1", font=("Segoe UI", 10))
        style.configure("TLabel", background=palette["bg"], foreground=palette["text"])
        style.configure("Panel.TLabel", background=palette["panel"], foreground=palette["text"])
        style.configure("Muted.TLabel", background=palette["panel"], foreground=palette["muted"])
        style.configure("Primary.TButton", font=("Segoe UI Semibold", 10), padding=(14, 8), background=palette["button"], foreground=palette["button_text"], borderwidth=0)
        style.map("Primary.TButton", background=[("active", palette["button_hover"]), ("disabled", "#94a3b8")])
        style.configure("Soft.TButton", font=("Segoe UI", 10), padding=(14, 8), background=palette["soft_button"], foreground=palette["text"], borderwidth=1)
        style.map("Soft.TButton", background=[("active", palette["soft_hover"])])
        style.configure("Treeview", rowheight=32, font=("Segoe UI", 10), background=palette["panel"], fieldbackground=palette["panel"], foreground=palette["text"], borderwidth=0)
        style.configure("Treeview.Heading", font=("Segoe UI Semibold", 9), background="#e2e8f0", foreground="#334155", padding=(8, 7), borderwidth=0)
        style.map("Treeview", background=[("selected", "#dbeafe")], foreground=[("selected", palette["text"])])

        header = ttk.Frame(self, style="Header.TFrame", padding=(18, 16, 18, 16))
        header.pack(fill=tk.X)
        title_group = ttk.Frame(header, style="Header.TFrame")
        title_group.pack(side=tk.LEFT)
        ttk.Label(title_group, text="Auto Comp", style="HeaderTitle.TLabel").pack(anchor=tk.W)
        ttk.Label(title_group, text="Run comps, merge review rules, and choose the best payout destination.", style="HeaderSub.TLabel").pack(anchor=tk.W, pady=(3, 0))
        actions = ttk.Frame(header, style="Header.TFrame")
        actions.pack(side=tk.RIGHT)
        ttk.Button(actions, text="Load Workbook", command=self.load_workbook, style="Soft.TButton").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(actions, text="Run All Comps", command=self.run_all_comps, style="Primary.TButton").pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(actions, text="Save Output", command=self.save_output, style="Soft.TButton").pack(side=tk.LEFT)

        controls = ttk.Frame(self, style="Panel.TFrame", padding=(16, 12, 16, 12))
        controls.pack(fill=tk.X, padx=16, pady=(14, 10))
        ttk.Label(controls, text="Workbook", style="Panel.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Entry(controls, textvariable=self.workbook_path).grid(row=0, column=1, sticky="ew", padx=(8, 12))
        ttk.Button(controls, text="Browse", command=self.browse_workbook, style="Soft.TButton").grid(row=0, column=2, sticky="e")
        ttk.Label(controls, text="Sheet", style="Panel.TLabel").grid(row=0, column=3, sticky="w", padx=(16, 8))
        self.sheet_combo = ttk.Combobox(controls, textvariable=self.sheet_name, state="readonly", width=18)
        self.sheet_combo.grid(row=0, column=4, sticky="w")
        controls.columnconfigure(1, weight=1)
        ttk.Label(controls, textvariable=self.summary_var, style="Muted.TLabel").grid(row=1, column=0, columnspan=5, sticky="w", pady=(10, 0))

        content = ttk.Frame(self, style="Panel.TFrame", padding=(1, 1, 1, 1))
        content.pack(fill=tk.BOTH, expand=True, padx=16, pady=(0, 12))
        self.tree = ttk.Treeview(content, columns=DISPLAY_COLUMNS, show="headings", selectmode="extended")
        for col in DISPLAY_COLUMNS:
            self.tree.heading(col, text=HEADINGS[col])
            self.tree.column(col, width=COLUMN_WIDTHS[col], minwidth=min(COLUMN_WIDTHS[col], 80), stretch=col == "card_title")
        self.tree.grid(row=0, column=0, sticky="nsew")
        y_scroll = ttk.Scrollbar(content, orient=tk.VERTICAL, command=self.tree.yview)
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll = ttk.Scrollbar(content, orient=tk.HORIZONTAL, command=self.tree.xview)
        x_scroll.grid(row=1, column=0, sticky="ew")
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        content.columnconfigure(0, weight=1)
        content.rowconfigure(0, weight=1)

        bottom = ttk.Frame(self, style="App.TFrame", padding=(16, 0, 16, 14))
        bottom.pack(fill=tk.X)
        ttk.Button(bottom, text="Open Card Ladder", command=lambda: webbrowser.open("https://app.cardladder.com/sales-history"), style="Soft.TButton").pack(side=tk.RIGHT)
        ttk.Button(bottom, text="Show Extension Folder", command=lambda: webbrowser.open(str(EXTENSION_DIR)), style="Soft.TButton").pack(side=tk.RIGHT, padx=(0, 8))
        ttk.Label(bottom, textvariable=self.status_var).pack(side=tk.LEFT)

    def browse_workbook(self) -> None:
        path = filedialog.askopenfilename(title="Choose workbook", filetypes=[("Excel workbook", "*.xlsx")])
        if not path:
            return
        self.workbook_path.set(path)
        self._load_sheet_names()

    def _load_sheet_names(self) -> None:
        path = Path(self.workbook_path.get())
        if not path.exists():
            return
        try:
            names = workbook_sheet_names(path)
            self.sheet_combo["values"] = names
            if self.sheet_name.get() not in names and names:
                self.sheet_name.set(names[-1])
        except Exception as error:
            self.status_var.set(str(error))

    def load_workbook(self) -> None:
        try:
            rows = read_card_rows(Path(self.workbook_path.get()), self.sheet_name.get())
            self.state.set_rows(rows)
            self._refresh_table()
            self.summary_var.set(f"{len(rows)} card rows ready for comping. Card Ladder enabled; ALT and CY are staged as next sources.")
            self.status_var.set("Workbook loaded.")
        except Exception as error:
            messagebox.showerror("Load failed", str(error))

    def run_all_comps(self) -> None:
        if not self.state.rows:
            self.load_workbook()
        if not self.state.rows:
            return
        command_id = self.state.start_all_comps()
        self._refresh_table()
        self.status_var.set(f"Run all comps queued. Waiting for Chrome extension to pick up command #{command_id}.")

    def save_output(self) -> None:
        if not self.state.rows:
            messagebox.showinfo("No rows", "Load and comp a workbook before saving.")
            return
        default = OUTPUT_DIR / "Blez x mikey MASTER SHEET - all comps.xlsx"
        path = filedialog.asksaveasfilename(
            title="Save comped workbook",
            initialdir=str(OUTPUT_DIR),
            initialfile=default.name,
            defaultextension=".xlsx",
            filetypes=[("Excel workbook", "*.xlsx")],
        )
        if not path:
            return
        self._apply_recommendations()
        write_results(Path(self.workbook_path.get()), self.sheet_name.get(), self.state.rows, Path(path))
        self.status_var.set(f"Saved {path}")

    def _apply_recommendations(self) -> None:
        for row in self.state.rows:
            source_value = first_number(row.card_ladder_value, row.alt_value, row.cy_value)
            if source_value is None:
                row.best_company = ""
                row.estimated_payout = None
                continue
            best_name, best_rate = max(PAYOUT_RATES.items(), key=lambda item: item[1])
            row.best_company = best_name
            row.estimated_payout = round(source_value * best_rate, 2)

    def _refresh_table(self) -> None:
        self._apply_recommendations()
        self.tree.delete(*self.tree.get_children())
        for row in self.state.rows:
            self.tree.insert("", tk.END, values=(
                row.excel_row,
                row.cert_number,
                row.grader,
                row.card_title,
                format_money(row.card_ladder_value),
                format_money(row.card_ladder_comps_average),
                format_money(row.alt_value),
                format_money(row.cy_value),
                row.best_company,
                format_money(row.estimated_payout),
                row.status,
            ))
        completed = sum(1 for row in self.state.rows if row.card_ladder_value is not None)
        self.summary_var.set(f"{len(self.state.rows)} rows | Card Ladder values: {completed} | ALT/CY adapters pending | Review payout rules pending")

    def _poll_events(self) -> None:
        try:
            while True:
                event = self.events.get_nowait()
                if event == "refresh":
                    self._refresh_table()
        except queue.Empty:
            pass
        snapshot = self.state.snapshot()
        if snapshot["extensionLastSeen"]:
            self.status_var.set(f"Bridge running. Extension last seen {snapshot['extensionLastSeen']}.")
        self.after(1000, self._poll_events)

    def destroy(self) -> None:
        self.bridge.stop()
        super().destroy()


def first_number(*values: float | None) -> float | None:
    for value in values:
        if value is not None:
            return value
    return None


def format_money(value: float | None) -> str:
    return "" if value is None else f"${value:,.2f}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workbook", type=Path)
    parser.add_argument("--sheet", default=DEFAULT_SHEET)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    CompOrchestratorApp(initial_workbook=args.workbook, initial_sheet=args.sheet).mainloop()
