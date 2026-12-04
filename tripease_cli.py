#!/usr/bin/env python3
"""TripEase GUI – Milestone #3. Microservices communicate over HTTP only."""
import json
import os
import math
import uuid
import re
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date, time
from urllib.parse import quote
import requests

DATA_FILE = 'trips.json'
CURRENCY_URL = 'http://127.0.0.1:8003'
ITINERARY_URL = 'http://127.0.0.1:8005'
EXPENSE_URL = 'http://127.0.0.1:8006'
ACCOMMODATION_URL = 'http://127.0.0.1:8007'
SERVICES = {'Currency Converter': CURRENCY_URL, 'Itinerary': ITINERARY_URL,
            'Expense': EXPENSE_URL, 'Accommodation': ACCOMMODATION_URL}


def load_trips():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, encoding='utf-8') as f:
        trips = json.load(f)
    used = {t['id'] for t in trips if t.get('id')}
    for t in trips:
        if not t.get('id'):
            t['id'] = new_id(t['name'], used)
            used.add(t['id'])
        t.setdefault('destinations', [])
    return trips


def new_id(name, used):
    base = re.sub(r'[^a-z0-9_-]+', '-', name.lower()).strip('-') or 'trip'
    candidate = base
    n = 2
    while candidate in used:
        candidate = f'{base}-{n}'
        n += 1
    return candidate


def save_trips(trips):
    with open(DATA_FILE + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(trips, f, indent=2)
    os.replace(DATA_FILE + '.tmp', DATA_FILE)


def safe_request(method, url, params=None, data=None):
    try:
        r = requests.request(method, url, params=params, json=data, timeout=4)
        try:
            body = r.json() if r.content else {}
        except ValueError:
            body = {'error': r.text or 'Invalid JSON response'}
            return None, body
        return r.status_code, body
    except requests.exceptions.RequestException as exc:
        return None, {'error': f'Cannot complete request to {url}.\n{exc}'}


class TripEaseApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('TripEase – Personal Travel Planner')
        self.geometry('780x600')
        self.minsize(640, 480)
        try:
            self.trips = load_trips()
            if self.trips:
                save_trips(self.trips)
        except (OSError, ValueError, TypeError, KeyError) as exc:
            messagebox.showerror('Trip data error', str(exc))
            self.destroy()
            return
        self.selected_index = None
        header = ttk.Frame(self, padding=10)
        header.pack(fill='x')
        ttk.Label(header, text='TripEase', font=('Helvetica', 18, 'bold')).pack(side='left')
        ttk.Label(header, text='  Organize trips with less stress').pack(side='left')
        self.container = ttk.Frame(self, padding=12)
        self.container.pack(fill='both', expand=True)
        self.show_home()

    def clear(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    def heading(self, title, description=''):
        ttk.Label(self.container, text=title, font=('Helvetica', 14, 'bold')).pack(anchor='w')
        if description:
            ttk.Label(self.container, text=description, wraplength=590).pack(anchor='w', pady=(0, 10))

    def buttons(self, parent, actions):
        row = ttk.Frame(parent)
        row.pack(fill='x', pady=5)
        for title, action in actions:
            ttk.Button(row, text=title, command=action).pack(side='left', padx=(0, 6))

    def persist(self):
        try:
            save_trips(self.trips)
            return True
        except OSError as exc:
            messagebox.showerror('Save failed', str(exc))
            return False

    def show_home(self):
        self.clear()
        self.selected_index = None
        self.buttons(self.container, [('+ Create New Trip', self.show_create),
                     ('Currency Converter', self.currency_convert),
                     ('Service Status', self.check_services), ('Help / About', self.show_help)])
        self.heading('My Trips')
        self.listbox = tk.Listbox(self.container, font=('Helvetica', 11))
        self.listbox.pack(fill='both', expand=True, pady=5)
        self.listbox.bind('<Double-Button-1>', lambda e: self.open_selected())
        for t in self.trips:
            self.listbox.insert('end', f"{t['name']}   {t['start']} – {t['end']}")
        if not self.trips:
            self.listbox.insert('end', 'No trips yet – create your first trip!')
        ttk.Button(self.container, text='Open Selected Trip', command=self.open_selected).pack(pady=5)

    def form(self, title, description, fields, submit, back, button='Save', choices=None):
        self.clear()
        self.heading(title, description)
        frame = ttk.Frame(self.container)
        frame.pack(fill='x')
        frame.columnconfigure(1, weight=1)
        variables = {}
        for i, (key, label, default) in enumerate(fields):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky='w', padx=(0, 12), pady=5)
            var = tk.StringVar(value=default)
            variables[key] = var
            widget = (ttk.Combobox(frame, textvariable=var, values=choices[key], state='readonly')
                      if choices and key in choices else ttk.Entry(frame, textvariable=var))
            widget.grid(row=i, column=1, sticky='ew', pady=5)
        def run():
            try:
                submit({k: v.get().strip() for k, v in variables.items()})
            except ValueError as exc:
                messagebox.showwarning('Invalid input', str(exc))
        self.buttons(self.container, [(button, run), ('Cancel', back)])

    @staticmethod
    def valid_date(value):
        try:
            if date.fromisoformat(value).isoformat() != value:
                raise ValueError()
        except ValueError:
            raise ValueError('Enter a valid date in YYYY-MM-DD format.')

    @staticmethod
    def amount(value):
        try:
            number = float(value)
        except ValueError:
            raise ValueError('Enter a valid numeric amount.')
        if not math.isfinite(number) or number < 0:
            raise ValueError('Amount must be finite and non-negative.')
        return number

    def trip_form(self, editing=False):
        trip = self.trips[self.selected_index] if editing else {}
        def submit(values):
            if not values['name']:
                raise ValueError('Trip name is required.')
            self.valid_date(values['start'])
            self.valid_date(values['end'])
            if values['end'] < values['start']:
                raise ValueError('End date cannot be before start date.')
            if editing:
                old = trip.copy()
                trip.update(values)
                if not self.persist():
                    trip.update(old)
                    return
                self.show_detail()
            else:
                values.update(id=new_id(values['name'], {t['id'] for t in self.trips}) + '-' + uuid.uuid4().hex[:8], destinations=[])
                self.trips.append(values)
                if not self.persist():
                    self.trips.pop()
                    return
                self.show_home()
        self.form('Edit Trip' if editing else 'Create a New Trip',
                  'A trip needs a name and dates.',
                  [(k, label, trip.get(k, '')) for k, label in [('name', 'Trip Name:'),
                   ('start', 'Start Date (YYYY-MM-DD):'), ('end', 'End Date (YYYY-MM-DD):')]],
                  submit, self.show_detail if editing else self.show_home, 'Save Trip')

    def show_create(self):
        self.trip_form()

    def edit_trip(self):
        self.trip_form(True)

    def open_selected(self):
        sel = self.listbox.curselection()
        if not sel or not self.trips:
            messagebox.showinfo('Select a trip', 'Please select a trip first.')
            return
        self.selected_index = sel[0]
        self.show_detail()

    def trip_id(self):
        return self.trips[self.selected_index]['id']

    def show_detail(self):
        self.clear()
        trip = self.trips[self.selected_index]
        self.heading(trip['name'], f"{trip['start']} – {trip['end']}")
        self.buttons(self.container, [('Edit Trip', self.edit_trip), ('Delete Trip', self.delete_trip)])
        ttk.Label(self.container, text='Destinations').pack(anchor='w')
        dest = tk.Listbox(self.container, height=5)
        dest.pack(fill='x')
        for d in trip['destinations'] or ['(none yet)']:
            dest.insert('end', d)
        self.buttons(self.container, [('+ Add Destination', self.add_destination)])
        for title, actions in [
            ('Itinerary', [('+ Add Activity', self.add_activity), ('View Itinerary', self.view_itinerary)]),
            ('Expenses', [('+ Log Expense', self.add_expense), ('View Expenses', self.view_expenses), ('View Expense Total', self.view_expense_total)]),
            ('Accommodation', [('+ Add Accommodation', self.add_accommodation), ('View Accommodations', self.view_accommodations)])]:
            section = ttk.LabelFrame(self.container, text=title, padding=5)
            section.pack(fill='x', pady=4)
            self.buttons(section, actions)
        self.buttons(self.container, [('Currency Converter', self.currency_convert), ('← Back to Trip List', self.show_home)])

    def add_destination(self):
        dest = simpledialog.askstring('Add Destination', 'Destination name:', parent=self)
        if dest and dest.strip():
            items = self.trips[self.selected_index]['destinations']
            items.append(dest.strip())
            if not self.persist():
                items.pop()
            self.show_detail()

    def delete_trip(self):
        if messagebox.askyesno('Confirm Delete', 'Remove this local trip and its destinations? Remote microservice records will not be deleted.'):
            idx = self.selected_index
            trip = self.trips.pop(idx)
            if self.persist():
                self.show_home()
            else:
                self.trips.insert(idx, trip)

    def request(self, method, url, params=None, data=None):
        code, body = safe_request(method, url, params, data)
        print(f'{method} {url} | params={params} | body={data} | status={code} | response={body}')
        if code is None or not 200 <= code < 300:
            messagebox.showerror('Service error', f'HTTP status: {code}\n{body}')
            return None
        return body

    def result(self, title, content, back):
        self.clear()
        self.heading(title)
        output = tk.Text(self.container, wrap='word', height=15)
        output.pack(fill='both', expand=True)
        output.insert('1.0', content or 'No records yet.')
        output.configure(state='disabled')
        self.buttons(self.container, [('← Back', back)])

    def currency_convert(self):
        back = self.show_home if self.selected_index is None else self.show_detail
        currencies = self.request('GET', CURRENCY_URL + '/currencies')
        if currencies is None:
            return
        codes = [item['code'] for item in currencies]
        if not codes:
            messagebox.showerror('Currency Converter', 'No supported currencies returned.')
            return
        def submit(v):
            amount = self.amount(v['amount'])
            data = self.request('GET', CURRENCY_URL + '/convert', params={
                'amount': amount, 'from_currency': v['from'].upper() or 'USD',
                'to_currency': v['to'].upper() or 'EUR'})
            if data is not None:
                messagebox.showinfo('Conversion Result', f"{amount} {data.get('fromCurrency')} = {data.get('convertedAmount')} {data.get('toCurrency')}\nExchange rate: {data.get('exchangeRate')}")
        self.form('Currency Converter', 'Convert travel money between supported currencies.',
                  [('amount', 'Amount:', '100'), ('from', 'From Currency:', 'USD'), ('to', 'To Currency:', 'EUR')], submit, back, 'Convert', choices={'from': codes, 'to': codes})

    def record_list(self, title, url, key, id_key, columns, refresh, edit=None):
        data = self.request('GET', url)
        if data is None:
            return
        records = data.get(key, [])
        self.clear()
        self.heading(title, f"{len(records)} record(s)")
        frame = ttk.Frame(self.container)
        frame.pack(fill='both', expand=True)
        tree = ttk.Treeview(frame, columns=[k for k, _ in columns], show='headings', selectmode='browse')
        for k, label in columns:
            tree.heading(k, text=label)
            tree.column(k, width=125, minwidth=70)
        scroll = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        tree.pack(fill='both', expand=True)
        for i, record in enumerate(records):
            tree.insert('', 'end', iid=str(i), values=[record.get(k, '') for k, _ in columns])

        def selected():
            selection = tree.selection()
            if not selection:
                messagebox.showinfo('Select a record', 'Please select a record first.')
                return None
            return records[int(selection[0])]

        def delete():
            record = selected()
            if record is not None and messagebox.askyesno('Confirm Delete', 'Permanently delete the selected record?'):
                if self.request('DELETE', url + '/' + quote(record[id_key], safe='')) is not None:
                    refresh()

        def details():
            record = selected()
            if record is not None:
                messagebox.showinfo('Record Details', '\n'.join(f'{k}: {v}' for k, v in record.items()))

        def edit_selected():
            record = selected()
            if record is not None:
                edit(record)

        actions = [('View Details', details), ('Delete Selected', delete)]
        if edit:
            actions.insert(1, ('Edit Selected', edit_selected))
        actions.extend([('Refresh', refresh), ('← Back', self.show_detail)])
        self.buttons(self.container, actions)

    def activity_form(self, record=None):
        editing = record is not None
        record = record or {}
        def submit(v):
            self.valid_date(v['date'])
            if not v['title']:
                raise ValueError('Activity title is required.')
            if v['time']:
                try:
                    if time.fromisoformat(v['time']).strftime('%H:%M') != v['time']:
                        raise ValueError()
                except ValueError:
                    raise ValueError('Enter a valid time (HH:MM).')
            url = ITINERARY_URL + '/itinerary'
            if editing:
                url += '/' + quote(self.trip_id(), safe='') + '/' + quote(record['activityId'], safe='')
            body = v if editing else {'tripId': self.trip_id(), **v}
            if self.request('PATCH' if editing else 'POST', url, data=body) is not None:
                messagebox.showinfo('Success', 'Activity saved.')
                self.view_itinerary() if editing else self.show_detail()
        fields = [('date', 'Date (YYYY-MM-DD):'), ('title', 'Activity Title:'),
                  ('time', 'Time (optional HH:MM):'), ('location', 'Location (optional):'), ('notes', 'Notes (optional):')]
        self.form('Edit Activity' if editing else 'Add Activity', 'Plan an activity for your trip.',
                  [(k, label, record.get(k, '')) for k, label in fields], submit,
                  self.view_itinerary if editing else self.show_detail)

    def add_activity(self):
        self.activity_form()

    def view_itinerary(self):
        self.record_list('Itinerary', ITINERARY_URL + '/itinerary/' + quote(self.trip_id(), safe=''),
                         'activities', 'activityId', [('date', 'Date'), ('time', 'Time'), ('title', 'Activity'),
                         ('location', 'Location')], self.view_itinerary, self.activity_form)

    def add_expense(self):
        def submit(v):
            amount = self.amount(v['amount'])
            if amount <= 0:
                raise ValueError('Expense amount must be positive.')
            if not v['description']:
                raise ValueError('Description is required.')
            body = {'tripId': self.trip_id(), 'amount': amount,
                    'description': v['description'], 'category': v['category'] or 'other'}
            if v['date']:
                self.valid_date(v['date'])
                body['date'] = v['date']
            if self.request('POST', EXPENSE_URL + '/expenses', data=body) is not None:
                messagebox.showinfo('Success', 'Expense logged.')
                self.show_detail()
        self.form('Log Expense', 'Use a consistent currency for all expenses in a trip.',
                  [('amount', 'Amount:', ''), ('description', 'Description:', ''),
                   ('category', 'Category:', 'other'), ('date', 'Date (optional YYYY-MM-DD):', date.today().isoformat())],
                  submit, self.show_detail, choices={'category': ['food', 'transport', 'activities', 'accommodation', 'other']})

    def view_expenses(self):
        self.record_list('Expenses', EXPENSE_URL + '/expenses/' + quote(self.trip_id(), safe=''),
                         'expenses', 'expenseId', [('date', 'Date'), ('description', 'Description'),
                         ('category', 'Category'), ('amount', 'Amount')], self.view_expenses)

    def view_expense_total(self):
        data = self.request('GET', EXPENSE_URL + '/expenses/' + quote(self.trip_id(), safe='') + '/total')
        if data is not None:
            self.result('Expense Total', f"Total: {data.get('total')}\n\nBy category:\n{json.dumps(data.get('byCategory', {}), indent=2)}", self.show_detail)

    def add_accommodation(self):
        def submit(v):
            if not v['name']:
                raise ValueError('Lodging name is required.')
            for key in ('checkIn', 'checkOut'):
                if v[key]:
                    self.valid_date(v[key])
            if v['checkIn'] and v['checkOut'] and v['checkOut'] < v['checkIn']:
                raise ValueError('Check-out cannot be before check-in.')
            body = {'tripId': self.trip_id(), **{k: x for k, x in v.items() if x}}
            if self.request('POST', ACCOMMODATION_URL + '/accommodations', data=body) is not None:
                messagebox.showinfo('Success', 'Accommodation added.')
                self.show_detail()
        self.form('Add Accommodation', 'Record lodging details for your trip.',
                  [('name', 'Lodging Name:', ''), ('address', 'Address (optional):', ''),
                   ('checkIn', 'Check-in (YYYY-MM-DD):', ''), ('checkOut', 'Check-out (YYYY-MM-DD):', ''), ('notes', 'Notes (optional):', '')], submit, self.show_detail)

    def view_accommodations(self):
        self.record_list('Accommodations', ACCOMMODATION_URL + '/accommodations/' + quote(self.trip_id(), safe=''),
                         'accommodations', 'accommodationId', [('name', 'Lodging'), ('address', 'Address'),
                         ('checkIn', 'Check-in'), ('checkOut', 'Check-out')], self.view_accommodations)

    def check_services(self):
        lines = []
        for name, url in SERVICES.items():
            code, _ = safe_request('GET', url + '/health')
            lines.append(f"{'UP' if code == 200 else 'DOWN'} — {name} ({url})")
        self.result('Service Status', '\n'.join(lines), self.show_home)

    def show_help(self):
        messagebox.showinfo('Help / About', 'TripEase helps you organize personal trips.\n\nCreate a trip, open it, and add destinations, activities, expenses or lodging.\nUse Currency Converter to convert money.\nCheck Service Status if a feature is unavailable.\n\nTrip details are stored locally; itinerary, expense and accommodation records are held in service memory and lost when those services restart.\nUse Cancel or Back to leave a screen without saving.')


if __name__ == '__main__':
    app = TripEaseApp()
    if getattr(app, "container", None) is not None:
        app.mainloop()
