import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime

# ---------- DATABASE CONNECTION ----------
def connect_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",           # replace with your MySQL username
            password="@Savi123",   # replace with your MySQL password
            database="tm"
        )
        return conn
    except mysql.connector.Error as e:
        messagebox.showerror("Database Error", f"Error connecting to database:\n{e}")
        return None


# ---------- FUNCTIONS ----------
def add_token():
    customer = entry_customer.get()
    service = entry_service.get()
    status = combo_status.get()

    if not customer or not service:
        messagebox.showwarning("Input Error", "Please enter both Customer and Service names.")
        return

    conn = connect_db()
    if conn:
        cur = conn.cursor()
        cur.execute("INSERT INTO tokens (customer_name, service_name, status) VALUES (%s, %s, %s)",
                    (customer, service, status))
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", "Token added successfully.")
        clear_entries()
        refresh_table()


def update_token():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Selection Error", "Please select a token to update.")
        return

    token_id = tree.item(selected[0])['values'][0]
    customer = entry_customer.get()
    service = entry_service.get()
    status = combo_status.get()

    conn = connect_db()
    if conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE tokens SET customer_name=%s, service_name=%s, status=%s WHERE token_id=%s",
            (customer, service, status, token_id)
        )
        conn.commit()
        conn.close()
        messagebox.showinfo("Success", f"Token #{token_id} updated successfully.")
        clear_entries()
        refresh_table()


def delete_token():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Selection Error", "Please select a token to delete.")
        return

    token_id = tree.item(selected[0])['values'][0]

    if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete token #{token_id}?"):
        conn = connect_db()
        if conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM tokens WHERE token_id=%s", (token_id,))
            conn.commit()
            conn.close()
            messagebox.showinfo("Deleted", f"Token #{token_id} deleted successfully.")
            refresh_table()


def refresh_table():
    for row in tree.get_children():
        tree.delete(row)

    conn = connect_db()
    if conn:
        cur = conn.cursor()
        cur.execute("SELECT * FROM tokens ORDER BY token_id DESC")
        rows = cur.fetchall()
        for r in rows:
            tree.insert("", tk.END, values=r)
        conn.close()


def clear_entries():
    entry_customer.delete(0, tk.END)
    entry_service.delete(0, tk.END)
    combo_status.set("Pending")


def on_row_select(event):
    selected = tree.selection()
    if selected:
        values = tree.item(selected[0])['values']
        entry_customer.delete(0, tk.END)
        entry_customer.insert(0, values[1])
        entry_service.delete(0, tk.END)
        entry_service.insert(0, values[2])
        combo_status.set(values[4])


# ---------- GUI ----------
root = tk.Tk()
root.title("Token Management System")
root.geometry("900x600")
root.configure(bg="#f4f4f4")

# --- Input Frame ---
frame_input = tk.LabelFrame(root, text="Token Details", font=("Arial", 12, "bold"), bg="#f4f4f4")
frame_input.pack(fill="x", padx=10, pady=10)

tk.Label(frame_input, text="Customer Name:", bg="#f4f4f4").grid(row=0, column=0, padx=10, pady=5)
entry_customer = tk.Entry(frame_input, width=25)
entry_customer.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_input, text="Service Name:", bg="#f4f4f4").grid(row=0, column=2, padx=10, pady=5)
entry_service = tk.Entry(frame_input, width=25)
entry_service.grid(row=0, column=3, padx=5, pady=5)

tk.Label(frame_input, text="Status:", bg="#f4f4f4").grid(row=0, column=4, padx=10, pady=5)
combo_status = ttk.Combobox(frame_input, values=["Pending", "In Progress", "Completed"], width=18)
combo_status.grid(row=0, column=5, padx=5, pady=5)
combo_status.set("Pending")

tk.Button(frame_input, text="Add Token", bg="#22c55e", fg="white", command=add_token).grid(row=1, column=1, pady=10)
tk.Button(frame_input, text="Update Token", bg="#3b82f6", fg="white", command=update_token).grid(row=1, column=2, pady=10)
tk.Button(frame_input, text="Delete Token", bg="#ef4444", fg="white", command=delete_token).grid(row=1, column=3, pady=10)
tk.Button(frame_input, text="Clear", bg="#6b7280", fg="white", command=clear_entries).grid(row=1, column=4, pady=10)

# --- Table Frame ---
frame_table = tk.LabelFrame(root, text="All Tokens", font=("Arial", 12, "bold"), bg="#f4f4f4")
frame_table.pack(fill="both", expand=True, padx=10, pady=10)

columns = ("ID", "Customer", "Service", "Issued Time", "Status")
tree = ttk.Treeview(frame_table, columns=columns, show="headings")
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=150)
tree.pack(fill="both", expand=True)

tree.bind("<<TreeviewSelect>>", on_row_select)

# --- Load Data ---
refresh_table()

root.mainloop()
