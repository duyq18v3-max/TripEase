
import json
import os
from datetime import datetime

DATA_FILE = "trips.json"


def load_trips():
    """Load trips from JSON. Returns empty list if file missing or corrupt."""
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        print("Warning: could not read data file – starting with empty list.")
        return []


def save_trips(trips):
    with open(DATA_FILE, "w") as f:
        json.dump(trips, f, indent=2)


def make_trip(name, start, end):
    return {
        "name": name,
        "start": start,
        "end": end,
        "destinations": []
    }



def banner():

    print("\n" + "=" * 55)
    print("  TripEase – Personal Travel Planner")
    print("  Organize trips with less stress")
    print("=" * 55)


def show_main_menu():

    print("\nMain Menu")
    print("  1. View Trip List")
    print("  2. Create New Trip")
    print("  3. Open a Trip (Add Destination / Edit / Delete)")
    print("  4. Help / About")
    print("  5. Exit")
    print("  (Tip: you can always type 'b' to go back)")


def view_trip_list(trips):

    print("\n--- My Trips ---")
    if not trips:
        print("No trips yet – create your first trip!")
        return
    for i, t in enumerate(trips, 1):
        print(f"  {i}. {t['name']}   {t['start']} – {t['end']}")
    print()


def create_trip(trips):

    print("\n--- Create a New Trip ---")
    print("A trip needs a name and dates so you can later add destinations.")
    print("(Cancel at any time by typing 'cancel')")

    name = input("Trip Name: ").strip()
    if name.lower() == "cancel":
        print("Cancelled – nothing saved.")
        return

    start = input("Start Date (YYYY-MM-DD): ").strip()
    if start.lower() == "cancel":
        print("Cancelled – nothing saved.")
        return

    end = input("End Date (YYYY-MM-DD): ").strip()
    if end.lower() == "cancel":
        print("Cancelled – nothing saved.")
        return


    if end < start:
        print("End date is before start date. Please try again.")
        return

    trips.append(make_trip(name, start, end))
    save_trips(trips)
    print(f"Trip '{name}' created successfully!")


def open_trip(trips):
    if not trips:
        print("No trips to open. Create one first.")
        return

    view_trip_list(trips)
    choice = input("Enter trip number (or 'b' to go back): ").strip()
    if choice.lower() == "b":
        return
    try:
        idx = int(choice) - 1
        if idx < 0 or idx >= len(trips):
            print("Invalid number.")
            return
    except ValueError:
        print("Please enter a number.")
        return

    trip = trips[idx]
    while True:
        print(f"\n--- {trip['name']} ({trip['start']} – {trip['end']}) ---")
        print("Destinations:")
        if trip["destinations"]:
            for d in trip["destinations"]:
                print(f"  • {d}")
        else:
            print("  (none yet)")
        print("\n  a. Add Destination")
        print("  e. Edit Trip details")
        print("  d. Delete this Trip")
        print("  b. Back to main menu")


        cmd = input("Choice: ").strip().lower()
        if cmd == "b":
            break
        elif cmd == "a":
            add_destination(trip)
            save_trips(trips)
        elif cmd == "e":
            edit_trip(trip)
            save_trips(trips)
        elif cmd == "d":

            confirm = input("Are you sure? This will permanently remove the trip and its destinations (y/n): ").strip().lower()
            if confirm == "y":
                trips.pop(idx)
                save_trips(trips)
                print("Trip deleted.")
                break
            else:
                print("Delete cancelled.")
        else:
            print("Unknown option.")


def add_destination(trip):

    print("\nAdd Destination (type 'cancel' to abort)")
    dest = input("Destination name: ").strip()
    if dest.lower() == "cancel" or not dest:
        print("Cancelled.")
        return
    trip["destinations"].append(dest)
    print(f"Added '{dest}'.")


def edit_trip(trip):
    print("\nEdit Trip (leave blank to keep current value, or type 'cancel')")
    name = input(f"Name [{trip['name']}]: ").strip()
    if name.lower() == "cancel":
        return
    if name:
        trip["name"] = name

    start = input(f"Start [{trip['start']}]: ").strip()
    if start.lower() == "cancel":
        return
    if start:
        trip["start"] = start

    end = input(f"End [{trip['end']}]: ").strip()
    if end.lower() == "cancel":
        return
    if end:
        trip["end"] = end

    print("Trip updated.")


def show_help():
    print("\n--- Help / About ---")
    print("TripEase helps you organize personal trips.")
    print("1. Create a trip with a name and dates.")
    print("2. Open the trip and add destinations.")
    print("3. Edit or delete trips whenever plans change.")
    print("All data is stored locally in trips.json – no account needed.")
    print("You can type 'b' or 'cancel' almost anywhere to go back.")
    input("\nPress Enter to return…")


def main():
    trips = load_trips()
    banner()
    while True:
        show_main_menu()
        choice = input("Choose an option: ").strip()
        if choice == "1":
            view_trip_list(trips)
        elif choice == "2":
            create_trip(trips)
        elif choice == "3":
            open_trip(trips)
        elif choice == "4":
            show_help()
        elif choice == "5":
            print("Goodbye – safe travels!")
            break
        else:
            print("Please enter 1-5.")


if __name__ == "__main__":
    main()
