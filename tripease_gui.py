"""
TripEase – Personal Travel Planner
Milestone #1 Main Program (simple Tkinter GUI)

Implements the same three user stories + Edit/Delete.
All 8 Inclusivity Heuristics are reflected in the UI.
"""

import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

DATA_FILE = "trips.json"


def load_trips():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except Exception:
        return []


def save_trips(trips):
    with open(DATA_FILE, "w") as f:
        json.dump(trips, f, indent=2)


class TripEaseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("TripEase – Personal Travel Planner")
        self.geometry("640x480")
        self.resizable(True, True)

        self.trips = load_trips()
        self.selected_index = None

        # ---- Header (IH#1 benefit text) ----
        header = ttk.Frame(self, padding=10)
        header.pack(fill="x")
        ttk.Label(header, text="TripEase", font=("Helvetica", 18, "bold")).pack(side="left")
        ttk.Label(header, text="  Organize trips with less stress",
                  font=("Helvetica", 11, "italic")).pack(side="left")

        # ---- Main content area ----
        self.container = ttk.Frame(self, padding=10)
        self.container.pack(fill="both", expand=True)

        self.show_home()

    # ---------- Screens ----------
    def clear(self):
        for w in self.container.winfo_children():
            w.destroy()

    def show_home(self):
        self.clear()
        self.selected_index = None

        # IH#6 explicit actions
        btn_frame = ttk.Frame(self.container)
        btn_frame.pack(fill="x", pady=(0, 10))
        ttk.Button(btn_frame, text="+ Create New Trip",
                   command=self.show_create).pack(side="left", padx=(0, 8))
        ttk.Button(btn_frame, text="Help / About",
                   command=self.show_help).pack(side="left")

        ttk.Label(self.container, text="My Trips", font=("Helvetica", 12, "bold")).pack(anchor="w")

        # List (IH#3 – compact info)
        self.listbox = tk.Listbox(self.container, height=12, font=("Helvetica", 11))
        self.listbox.pack(fill="both", expand=True, pady=5)
        self.listbox.bind("<Double-Button-1>", lambda e: self.open_selected())

        if not self.trips:
            self.listbox.insert("end", "No trips yet – create your first trip!")
        else:
            for t in self.trips:
                self.listbox.insert("end", f"{t['name']}   {t['start']} – {t['end']}")

        ttk.Button(self.container, text="Open Selected Trip",
                   command=self.open_selected).pack(pady=5)

    def show_create(self):
        self.clear()
        # IH#1 benefit
        ttk.Label(self.container, text="Create a New Trip",
                  font=("Helvetica", 14, "bold")).pack(anchor="w")
        ttk.Label(self.container,
                  text="A trip needs a name and dates so you can later add destinations.",
                  wraplength=500).pack(anchor="w", pady=(0, 10))

        form = ttk.Frame(self.container)
        form.pack(fill="x")

        ttk.Label(form, text="Trip Name:").grid(row=0, column=0, sticky="w", pady=4)
        name_var = tk.StringVar()
        ttk.Entry(form, textvariable=name_var, width=40).grid(row=0, column=1, pady=4)

        ttk.Label(form, text="Start Date (YYYY-MM-DD):").grid(row=1, column=0, sticky="w", pady=4)
        start_var = tk.StringVar()
        ttk.Entry(form, textvariable=start_var, width=40).grid(row=1, column=1, pady=4)

        ttk.Label(form, text="End Date (YYYY-MM-DD):").grid(row=2, column=0, sticky="w", pady=4)
        end_var = tk.StringVar()
        ttk.Entry(form, textvariable=end_var, width=40).grid(row=2, column=1, pady=4)

        def save():
            name = name_var.get().strip()
            start = start_var.get().strip()
            end = end_var.get().strip()
            if not name or not start or not end:
                messagebox.showwarning("Missing info", "Please fill all fields.")
                return
            if end < start:
                messagebox.showwarning("Invalid dates", "End date is before start date.")
                return
            self.trips.append({"name": name, "start": start, "end": end, "destinations": []})
            save_trips(self.trips)
            messagebox.showinfo("Success", f"Trip '{name}' created!")
            self.show_home()

        btn_row = ttk.Frame(self.container)
        btn_row.pack(pady=15)
        # IH#5 / IH#2 – Cancel costs nothing
        ttk.Button(btn_row, text="Save Trip", command=save).pack(side="left", padx=5)
        ttk.Button(btn_row, text="Cancel", command=self.show_home).pack(side="left", padx=5)

    def open_selected(self):
        sel = self.listbox.curselection()
        if not sel or not self.trips:
            messagebox.showinfo("Select a trip", "Please select a trip first.")
            return
        self.selected_index = sel[0]
        self.show_detail()

    def show_detail(self):
        self.clear()
        trip = self.trips[self.selected_index]

        ttk.Label(self.container, text=trip["name"],
                  font=("Helvetica", 14, "bold")).pack(anchor="w")
        ttk.Label(self.container,
                  text=f"{trip['start']} – {trip['end']}").pack(anchor="w", pady=(0, 8))

        # Edit / Delete (IH#4 familiar placement, IH#8 red-ish warning via messagebox)
        action = ttk.Frame(self.container)
        action.pack(fill="x", pady=5)
        ttk.Button(action, text="Edit Trip", command=self.edit_trip).pack(side="left", padx=(0, 6))
        ttk.Button(action, text="Delete Trip", command=self.delete_trip).pack(side="left")

        ttk.Label(self.container, text="Destinations",
                  font=("Helvetica", 11, "bold")).pack(anchor="w", pady=(10, 2))

        dest_list = tk.Listbox(self.container, height=6)
        dest_list.pack(fill="x")
        for d in trip["destinations"]:
            dest_list.insert("end", d)
        if not trip["destinations"]:
            dest_list.insert("end", "(none yet)")

        ttk.Button(self.container, text="+ Add Destination",
                   command=self.add_destination).pack(pady=8)

        # IH#5 backtracking
        ttk.Button(self.container, text="← Back to Trip List",
                   command=self.show_home).pack(pady=5)

    def add_destination(self):
        # IH#3 – appears only when requested
        dest = simpledialog.askstring("Add Destination", "Destination name:")
        if dest and dest.strip():
            self.trips[self.selected_index]["destinations"].append(dest.strip())
            save_trips(self.trips)
            self.show_detail()

    def edit_trip(self):
        trip = self.trips[self.selected_index]
        name = simpledialog.askstring("Edit Name", "Trip name:", initialvalue=trip["name"])
        if name is None:
            return
        start = simpledialog.askstring("Edit Start", "Start date:", initialvalue=trip["start"])
        if start is None:
            return
        end = simpledialog.askstring("Edit End", "End date:", initialvalue=trip["end"])
        if end is None:
            return
        trip["name"] = name.strip() or trip["name"]
        trip["start"] = start.strip() or trip["start"]
        trip["end"] = end.strip() or trip["end"]
        save_trips(self.trips)
        self.show_detail()

    def delete_trip(self):
        # IH#8 – confirmation
        if messagebox.askyesno("Confirm Delete",
                               "Are you sure? This will permanently remove the trip and its destinations."):
            self.trips.pop(self.selected_index)
            save_trips(self.trips)
            self.show_home()

    def show_help(self):
        messagebox.showinfo(
            "Help / About",
            "TripEase helps you organize personal trips.\n\n"
            "1. Create a trip with a name and dates.\n"
            "2. Open the trip and add destinations.\n"
            "3. Edit or delete trips whenever plans change.\n\n"
            "All data is stored locally – no account needed.\n"
            "You can Cancel or go Back at almost every step."
        )


if __name__ == "__main__":
    app = TripEaseApp()
    app.mainloop()
