import json
import random
import string
import tkinter as tk
from tkinter import ttk, messagebox

DB_FILE = "data.json"


# ---------------------------------------------------------------
#  BACKEND (your original logic, cleaned up)
# ---------------------------------------------------------------
class Bank:
    data = []

    @classmethod
    def load(cls):
        try:
            with open(DB_FILE, "r") as fs:
                cls.data = json.load(fs)
        except (FileNotFoundError, json.JSONDecodeError):
            cls.data = []

    @classmethod
    def save(cls):
        with open(DB_FILE, "w") as fs:
            json.dump(cls.data, fs, indent=4)

    @staticmethod
    def generate_account_no():
        digits = random.choices(string.digits, k=3)
        alpha = random.choices(string.ascii_letters, k=2)
        special = random.choices("!@#$%^&*()", k=2)
        acc = digits + alpha + special
        random.shuffle(acc)
        return "".join(acc)

    @classmethod
    def find(cls, acc_no, pin):
        for user in cls.data:
            if user["accountNo."] == acc_no and str(user["pin"]) == str(pin):
                return user
        return None


# ---------------------------------------------------------------
#  GUI
# ---------------------------------------------------------------
class BankApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Bank Management System")
        self.geometry("560x520")
        self.resizable(False, False)

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
        style.configure("TButton", padding=6, font=("Segoe UI", 10, "bold"))
        style.configure("TLabel", font=("Segoe UI", 10))

        ttk.Label(self, text="🏦 Bank Management System",
                  style="Title.TLabel").pack(pady=10)

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.build_create_tab()
        self.build_deposit_tab()
        self.build_withdraw_tab()
        self.build_details_tab()
        self.build_update_tab()
        self.build_delete_tab()

    # ---------- helpers ----------
    def make_tab(self, title):
        frame = ttk.Frame(self.tabs, padding=15)
        self.tabs.add(frame, text=title)
        return frame

    @staticmethod
    def make_form(parent, fields):
        """fields = [(key, label, is_secret), ...] -> dict of Entry widgets"""
        entries = {}
        for i, (key, label, secret) in enumerate(fields):
            ttk.Label(parent, text=label).grid(row=i, column=0, sticky="w", pady=6)
            entry = ttk.Entry(parent, width=32, show="*" if secret else "")
            entry.grid(row=i, column=1, padx=10, pady=6)
            entries[key] = entry
        return entries

    @staticmethod
    def clear(entries):
        for e in entries.values():
            e.delete(0, tk.END)

    @staticmethod
    def valid_pin(pin):
        return pin.isdigit() and len(pin) == 4

    def get_user(self, entries):
        """Returns the user dict or None (and shows an error)."""
        acc = entries["acc"].get().strip()
        pin = entries["pin"].get().strip()
        if not acc or not pin:
            messagebox.showwarning("Missing data", "Enter account number and PIN.")
            return None
        user = Bank.find(acc, pin)
        if user is None:
            messagebox.showerror("Error", "No such user exists.")
        return user

    # ---------- 1. Create account ----------
    def build_create_tab(self):
        tab = self.make_tab("Create")
        self.c = self.make_form(tab, [
            ("name", "Name", False),
            ("age", "Age", False),
            ("contact", "Contact", False),
            ("email", "Email ID", False),
            ("pin", "4-digit PIN", True),
        ])
        ttk.Button(tab, text="Create Account",
                   command=self.create_account).grid(row=6, column=0, columnspan=2, pady=15)

    def create_account(self):
        name = self.c["name"].get().strip()
        age = self.c["age"].get().strip()
        contact = self.c["contact"].get().strip()
        email = self.c["email"].get().strip()
        pin = self.c["pin"].get().strip()

        if not all([name, age, contact, email, pin]):
            messagebox.showwarning("Missing data", "Please fill in all fields.")
            return
        if not age.isdigit() or not contact.isdigit():
            messagebox.showerror("Invalid", "Age and contact must be numbers.")
            return
        if int(age) < 18:
            messagebox.showerror("Not allowed", "You must be 18 or older.")
            return
        if not self.valid_pin(pin):
            messagebox.showerror("Invalid", "PIN must be exactly 4 digits.")
            return

        info = {
            "name": name,
            "age": int(age),
            "contact": int(contact),
            "email": email,
            "pin": int(pin),
            "accountNo.": Bank.generate_account_no(),
            "balance": 0,
        }
        Bank.data.append(info)
        Bank.save()
        self.clear(self.c)
        self.show_account_popup(info)

    def show_account_popup(self, info):
        win = tk.Toplevel(self)
        win.title("Account Created")
        win.geometry("340x270")
        win.resizable(False, False)
        ttk.Label(win, text="Account created successfully!",
                  style="Title.TLabel").pack(pady=10)
        ttk.Label(win, text="Your account number (copy it):").pack()
        acc = ttk.Entry(win, width=20, justify="center", font=("Consolas", 14))
        acc.insert(0, info["accountNo."])
        acc.configure(state="readonly")
        acc.pack(pady=8)
        ttk.Label(win, text=f"Name: {info['name']}").pack()
        ttk.Label(win, text=f"Email: {info['email']}").pack()
        ttk.Button(win, text="OK", command=win.destroy).pack(pady=15)

    # ---------- 2. Deposit ----------
    def build_deposit_tab(self):
        tab = self.make_tab("Deposit")
        self.d = self.make_form(tab, [
            ("acc", "Account Number", False),
            ("pin", "4-digit PIN", True),
            ("amount", "Amount to deposit", False),
        ])
        ttk.Button(tab, text="Deposit",
                   command=self.deposit).grid(row=3, column=0, columnspan=2, pady=15)

    def deposit(self):
        user = self.get_user(self.d)
        if not user:
            return
        amount = self.d["amount"].get().strip()
        if not amount.isdigit() or int(amount) <= 0:
            messagebox.showerror("Invalid", "Enter a valid positive amount.")
            return
        amount = int(amount)
        if amount > 10000:
            messagebox.showerror("Limit", "Sorry, too big an amount (max 10000 per deposit).")
            return
        user["balance"] += amount
        Bank.save()
        messagebox.showinfo("Success", f"Money deposited successfully.\nNew balance: {user['balance']}")
        self.clear(self.d)

    # ---------- 3. Withdraw ----------
    def build_withdraw_tab(self):
        tab = self.make_tab("Withdraw")
        self.w = self.make_form(tab, [
            ("acc", "Account Number", False),
            ("pin", "4-digit PIN", True),
            ("amount", "Amount to withdraw", False),
        ])
        ttk.Button(tab, text="Withdraw",
                   command=self.withdraw).grid(row=3, column=0, columnspan=2, pady=15)

    def withdraw(self):
        user = self.get_user(self.w)
        if not user:
            return
        amount = self.w["amount"].get().strip()
        if not amount.isdigit() or int(amount) <= 0:
            messagebox.showerror("Invalid", "Enter a valid positive amount.")
            return
        amount = int(amount)
        if user["balance"] < amount:
            messagebox.showerror("Error", "Insufficient funds.")
            return
        user["balance"] -= amount
        Bank.save()
        messagebox.showinfo("Success", f"Money withdrawn successfully.\nNew balance: {user['balance']}")
        self.clear(self.w)

    # ---------- 4. Show details ----------
    def build_details_tab(self):
        tab = self.make_tab("Details")
        self.s = self.make_form(tab, [
            ("acc", "Account Number", False),
            ("pin", "4-digit PIN", True),
        ])
        ttk.Button(tab, text="Show Details",
                   command=self.show_details).grid(row=2, column=0, columnspan=2, pady=10)
        self.details_box = tk.Text(tab, height=10, width=48, state="disabled",
                                   font=("Consolas", 10), bg="#f4f4f4")
        self.details_box.grid(row=3, column=0, columnspan=2, pady=5)

    def show_details(self):
        user = self.get_user(self.s)
        if not user:
            return
        lines = []
        for key, value in user.items():
            if key == "pin":
                value = "****"
            lines.append(f"{key:<12} -> {value}")
        self.details_box.configure(state="normal")
        self.details_box.delete("1.0", tk.END)
        self.details_box.insert(tk.END, "\n".join(lines))
        self.details_box.configure(state="disabled")

    # ---------- 5. Update details ----------
    def build_update_tab(self):
        tab = self.make_tab("Update")
        self.u = self.make_form(tab, [
            ("acc", "Account Number", False),
            ("pin", "Current PIN", True),
            ("name", "New name", False),
            ("new_pin", "New PIN", True),
            ("age", "New age", False),
            ("email", "New email", False),
            ("contact", "New contact", False),
        ])
        ttk.Label(tab, text="Leave a field empty if there is no change.\n"
                            "Account number and balance cannot be updated.",
                  foreground="gray").grid(row=7, column=0, columnspan=2, pady=5)
        ttk.Button(tab, text="Update Details",
                   command=self.update_details).grid(row=8, column=0, columnspan=2, pady=10)

    def update_details(self):
        user = self.get_user(self.u)
        if not user:
            return

        name = self.u["name"].get().strip()
        new_pin = self.u["new_pin"].get().strip()
        age = self.u["age"].get().strip()
        email = self.u["email"].get().strip()
        contact = self.u["contact"].get().strip()

        if new_pin and not self.valid_pin(new_pin):
            messagebox.showerror("Invalid", "PIN must be exactly 4 digits.")
            return
        if age and (not age.isdigit() or int(age) < 18):
            messagebox.showerror("Invalid", "Age must be a number, 18 or above.")
            return
        if contact and not contact.isdigit():
            messagebox.showerror("Invalid", "Contact must be numeric.")
            return

        if name:
            user["name"] = name
        if new_pin:
            user["pin"] = int(new_pin)
        if age:
            user["age"] = int(age)
        if email:
            user["email"] = email
        if contact:
            user["contact"] = int(contact)

        Bank.save()
        messagebox.showinfo("Success", "Details updated successfully.")
        self.clear(self.u)

    # ---------- 6. Delete ----------
    def build_delete_tab(self):
        tab = self.make_tab("Delete")
        self.x = self.make_form(tab, [
            ("acc", "Account Number", False),
            ("pin", "4-digit PIN", True),
        ])
        ttk.Button(tab, text="Delete Account",
                   command=self.delete_user).grid(row=2, column=0, columnspan=2, pady=15)

    def delete_user(self):
        user = self.get_user(self.x)
        if not user:
            return
        if messagebox.askyesno("Confirm", "Do you really want to delete your account?"):
            Bank.data.remove(user)
            Bank.save()
            messagebox.showinfo("Deleted", "User deleted successfully.")
            self.clear(self.x)


if __name__ == "__main__":
    Bank.load()
    BankApp().mainloop()