"""
LMS.py

A Library Management System using Python's Tkinter for the GUI and SQLite for the backend database.
Features include:
- User registration and login (Admin Staff / Student) with salted password hashing
- Add, delete, view, search, and issue/return books
- Cross-platform GUI-based operations with persistent SQLite storage

Tables:
- empdetail: Employee/Admin staff credentials
- studetail: Student credentials
- books: Book records
- issuedetail: Issued book records

Author: CodeX0610
"""

from tkinter import *
from tkinter import ttk, messagebox
import sqlite3
import hashlib
import os
import hmac
from pathlib import Path

# Table Names
empTable = "empdetail"      # Employee Table
stuTable = "studetail"      # Student Table
bookTable = "books"         # Book Table
issueTable = "issuedetail"  # Issue Table

# Initialize main Tkinter window
root = Tk()
root.title("Library Management System")
root.geometry("1280x720")

# Cross-platform window maximization
try:
    root.state("zoomed")
except TclError:
    try:
        root.attributes("-zoomed", True)
    except TclError:
        pass

# Set theme for ttk widgets with cross-platform fallback
s = ttk.Style()
for theme in ("vista", "clam", "default"):
    if theme in s.theme_names():
        s.theme_use(theme)
        break

# Role / UI state tracking
state1 = "disabled"
state2 = "disabled"
state3 = "disabled"
current_user_id = None
current_user_role = None

# Cross-platform database directory setup
db_dir = Path.home() / "Documents" / "Library Database"
db_dir.mkdir(parents=True, exist_ok=True)
db_path = db_dir / "mydatabase.db"

# SQLite connection setup
con = sqlite3.connect(db_path)
cur = con.cursor()

# Create required tables
con.execute(
    """CREATE TABLE IF NOT EXISTS empdetail (
        empid VARCHAR(20) PRIMARY KEY,
        name VARCHAR(50),
        password VARCHAR(128)
    );"""
)
con.execute(
    """CREATE TABLE IF NOT EXISTS studetail (
        rollno VARCHAR(20) PRIMARY KEY,
        name VARCHAR(50),
        password VARCHAR(128)
    );"""
)
con.execute(
    """CREATE TABLE IF NOT EXISTS books (
        bid VARCHAR(20) PRIMARY KEY,
        title VARCHAR(100),
        subject VARCHAR(50),
        author VARCHAR(50),
        status VARCHAR(20) NOT NULL DEFAULT 'Available'
    );"""
)
con.execute(
    """CREATE TABLE IF NOT EXISTS issuedetail (
        bid VARCHAR(20) PRIMARY KEY,
        issueto VARCHAR(20),
        issueby VARCHAR(20),
        FOREIGN KEY (bid) REFERENCES books(bid)
    );"""
)
con.commit()


# ------------------- Security Helpers -------------------

def hash_password(password: str) -> str:
    """Hash a password with a random 16-byte salt using PBKDF2-HMAC-SHA256."""
    salt = os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 100_000)
    return f"{salt.hex()}:{dk.hex()}"


def verify_password(stored_password: str, provided_password: str) -> bool:
    """Verify a password against a stored 'salt:hash' string (or legacy plaintext)."""
    if ":" in stored_password:
        try:
            salt_hex, hash_hex = stored_password.split(":", 1)
            salt = bytes.fromhex(salt_hex)
            dk = hashlib.pbkdf2_hmac("sha256", provided_password.encode("utf-8"), salt, 100_000)
            return hmac.compare_digest(dk.hex(), hash_hex)
        except ValueError:
            return False
    # Fallback for any pre-existing legacy plaintext rows
    return hmac.compare_digest(stored_password, provided_password)


# ------------------- UI Helpers -------------------

def clear_display_frame():
    """Destroy all widgets currently inside displayFrame."""
    for widget in displayFrame.winfo_children():
        widget.destroy()


def clear_auth_fields():
    """Clear the top-bar login/registration input fields."""
    ent1.delete(0, END)
    ent2.delete(0, END)
    ent3.delete(0, END)
    ent4.current(0)


# ------------------- Authentication Functions -------------------

def logout():
    """Log out the current user, reset the UI, and show a confirmation message."""
    global state1, state2, state3, current_user_id, current_user_role
    clear_display_frame()
    state1 = state2 = state3 = "disabled"
    current_user_id = None
    current_user_role = None
    Menu()
    messagebox.showinfo("Logged out", "You have successfully logged out.")


def gettingDetails():
    """
    Register a new admin staff or student in the system.
    Checks for valid input and inserts into the appropriate table using parameterized queries.
    """
    uid = ent1.get().strip()
    name = ent2.get().strip()
    pwd = ent3.get()
    role = ent4.get().strip()

    if not uid or not name or not pwd or not role:
        messagebox.showwarning("Input Error", "All fields (Unique ID, Name, Password, Role) are required to register.")
        return

    hashed_pwd = hash_password(pwd)
    try:
        if role == "Admin Staff":
            cur.execute("INSERT INTO empdetail (empid, name, password) VALUES (?, ?, ?)", (uid, name, hashed_pwd))
        elif role == "Student":
            cur.execute("INSERT INTO studetail (rollno, name, password) VALUES (?, ?, ?)", (uid, name, hashed_pwd))
        else:
            messagebox.showwarning("Role Error", "Please select a valid role.")
            return
        con.commit()
        clear_auth_fields()
        messagebox.showinfo("Success", f"{role} registered successfully!")
    except sqlite3.IntegrityError:
        messagebox.showerror("Duplicate ID", f"The ID '{uid}' is already registered under {role}.")
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not register user: {e}")


def gettingLoginDetails():
    """
    Login function for Admin Staff or Student.
    Checks credentials and updates UI state if successful.
    """
    global state1, state2, state3, current_user_id, current_user_role
    uid = ent1.get().strip()
    pwd = ent3.get()
    role = ent4.get().strip()

    if not uid or not pwd or not role:
        messagebox.showwarning("Input Error", "Please enter Unique ID, Password, and Role to log in.")
        return

    try:
        if role == "Admin Staff":
            cur.execute("SELECT name, password FROM empdetail WHERE empid = ?", (uid,))
        elif role == "Student":
            cur.execute("SELECT name, password FROM studetail WHERE rollno = ?", (uid,))
        else:
            messagebox.showwarning("Role Error", "Please select a valid role.")
            return

        row = cur.fetchone()
        if row and verify_password(row[1], pwd):
            current_user_id = uid
            current_user_role = role
            if role == "Admin Staff":
                state1 = state2 = state3 = "normal"
            else:
                # Students can view and search books, and log out
                state1 = "disabled"
                state2 = "normal"
                state3 = "normal"
            clear_auth_fields()
            Menu()
            clear_display_frame()
            welcome_lbl = Label(
                displayFrame,
                text=f"Welcome, {row[0]}!\nRole: {role}",
                font=("Arial", 20, "bold"),
                bg="white",
            )
            welcome_lbl.place(relx=0.5, rely=0.45, anchor=CENTER)
            messagebox.showinfo("Login Successful", f"Logged in as {row[0]} ({role}).")
        else:
            messagebox.showerror("Login Failed", "Invalid ID, password, or role.")
    except Exception as e:
        messagebox.showerror("Database Error", f"Login error: {e}")


# ------------------- Navigation Menu -------------------

def Menu():
    """
    Main menu for module navigation.
    Enables/disables buttons based on user role and login state.
    """
    for widget in moduleFrame.winfo_children():
        if widget != headingLabel:
            widget.destroy()

    buttons = [
        ("Add Book Details", addBooks, state1),
        ("Delete Book", delete, state1),
        ("View Book List", View, state2),
        ("Search Book", searchBook, state2),
        ("Issue Book to Student", issueBook, state1),
        ("Return Book", ReturnBook, state1),
        ("View Issued Books", displayissuedbooks, state1),
        ("Logout", logout, state3),
    ]

    y_pos = 0.18
    for text, cmd, st in buttons:
        btn = Button(
            moduleFrame,
            text=text,
            font=("Arial", 12, "bold"),
            state=st,
            command=cmd,
        )
        btn.place(relx=0.1, rely=y_pos, relwidth=0.8, relheight=0.075)
        y_pos += 0.095


# ------------------- Book Management Functions -------------------

def bookRegister(bid_ent, title_ent, subject_ent, author_ent):
    """Register a new book in the database."""
    bid = bid_ent.get().strip()
    title = title_ent.get().strip()
    subject = subject_ent.get().strip()
    author = author_ent.get().strip()

    if not bid or not title or not subject or not author:
        messagebox.showwarning("Input Error", "All fields are required to add a book.")
        return

    try:
        cur.execute(
            "INSERT INTO books (bid, title, subject, author, status) VALUES (?, ?, ?, ?, 'Available')",
            (bid, title, subject, author),
        )
        con.commit()
        messagebox.showinfo("Success", "Book added successfully!")
        for entry in (bid_ent, title_ent, subject_ent, author_ent):
            entry.delete(0, END)
    except sqlite3.IntegrityError:
        messagebox.showerror("Duplicate ID", f"A book with ID '{bid}' already exists.")
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not add book: {e}")


def addBooks():
    """Switch UI to the 'Add Book Details' form."""
    clear_display_frame()
    Label(displayFrame, text="Add Book Details", font=("Times New Roman", 22, "bold"), bg="white").place(
        relx=0.5, rely=0.1, anchor=CENTER
    )

    labels = ["Book ID:", "Title:", "Subject:", "Author:"]
    entries = []
    y = 0.25
    for text in labels:
        Label(displayFrame, text=text, font=("Arial", 13, "bold"), bg="white").place(relx=0.15, rely=y)
        ent = Entry(displayFrame, font=("Arial", 13))
        ent.place(relx=0.35, rely=y, relwidth=0.5)
        entries.append(ent)
        y += 0.12

    Button(
        displayFrame,
        text="SUBMIT",
        font=("Arial", 12, "bold"),
        command=lambda: bookRegister(*entries),
    ).place(relx=0.35, rely=0.78, relwidth=0.3, relheight=0.07)


def deleteBook(bid_ent):
    """Delete a book from the database by Book ID."""
    bid = bid_ent.get().strip()
    if not bid:
        messagebox.showwarning("Input Error", "Please enter a Book ID.")
        return

    try:
        cur.execute("SELECT status FROM books WHERE bid = ?", (bid,))
        row = cur.fetchone()
        if not row:
            messagebox.showerror("Not Found", f"No book found with ID '{bid}'.")
            return
        cur.execute("DELETE FROM issuedetail WHERE bid = ?", (bid,))
        cur.execute("DELETE FROM books WHERE bid = ?", (bid,))
        con.commit()
        messagebox.showinfo("Success", f"Book '{bid}' deleted successfully.")
        bid_ent.delete(0, END)
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not delete book: {e}")


def delete():
    """Switch UI to the 'Delete Book' form."""
    clear_display_frame()
    Label(displayFrame, text="Delete Book", font=("Times New Roman", 22, "bold"), bg="white").place(
        relx=0.5, rely=0.15, anchor=CENTER
    )
    Label(displayFrame, text="Book ID:", font=("Arial", 13, "bold"), bg="white").place(relx=0.2, rely=0.38)
    bid_ent = Entry(displayFrame, font=("Arial", 13))
    bid_ent.place(relx=0.38, rely=0.38, relwidth=0.4)

    Button(
        displayFrame,
        text="DELETE",
        font=("Arial", 12, "bold"),
        command=lambda: deleteBook(bid_ent),
    ).place(relx=0.35, rely=0.55, relwidth=0.3, relheight=0.07)


def displayissuedbooks():
    """Display a list of currently issued books (Book ID, Title, Issued To, Issued By)."""
    clear_display_frame()
    Label(displayFrame, text="Currently Issued Books", font=("Times New Roman", 22, "bold"), bg="white").place(
        relx=0.5, rely=0.08, anchor=CENTER
    )

    cols = ("Book ID", "Title", "Issued To (Roll No)", "Issued By (Emp ID)")
    tree = ttk.Treeview(displayFrame, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=150, anchor=CENTER)

    try:
        cur.execute(
            """SELECT i.bid, b.title, i.issueto, i.issueby
               FROM issuedetail i
               LEFT JOIN books b ON i.bid = b.bid"""
        )
        for row in cur.fetchall():
            tree.insert("", END, values=row)
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not load issued books: {e}")

    tree.place(relx=0.05, rely=0.16, relwidth=0.9, relheight=0.76)


def issue(bid_ent, roll_ent, emp_ent):
    """Issue a book to a student after validating Book ID, Student Roll No, and Admin Employee ID."""
    bid = bid_ent.get().strip()
    rollno = roll_ent.get().strip()
    empid = emp_ent.get().strip()

    if not bid or not rollno or not empid:
        messagebox.showwarning("Input Error", "All fields are required to issue a book.")
        return

    try:
        cur.execute("SELECT status FROM books WHERE bid = ?", (bid,))
        book_row = cur.fetchone()
        if not book_row:
            messagebox.showerror("Error", f"Book ID '{bid}' does not exist.")
            return
        if book_row[0] != "Available":
            messagebox.showerror("Unavailable", f"Book ID '{bid}' is already issued.")
            return

        cur.execute("SELECT rollno FROM studetail WHERE rollno = ?", (rollno,))
        if not cur.fetchone():
            messagebox.showerror("Error", f"Student Roll No '{rollno}' not found.")
            return

        cur.execute("SELECT empid FROM empdetail WHERE empid = ?", (empid,))
        if not cur.fetchone():
            messagebox.showerror("Error", f"Employee ID '{empid}' not found.")
            return

        cur.execute("INSERT INTO issuedetail (bid, issueto, issueby) VALUES (?, ?, ?)", (bid, rollno, empid))
        cur.execute("UPDATE books SET status = 'Issued' WHERE bid = ?", (bid,))
        con.commit()
        messagebox.showinfo("Success", f"Book '{bid}' issued to student '{rollno}'.")
        for ent in (bid_ent, roll_ent, emp_ent):
            ent.delete(0, END)
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not issue book: {e}")


def issueBook():
    """Switch UI to the 'Issue Book to Student' form."""
    clear_display_frame()
    Label(displayFrame, text="Issue Book to Student", font=("Times New Roman", 22, "bold"), bg="white").place(
        relx=0.5, rely=0.12, anchor=CENTER
    )

    labels = ["Book ID:", "Student Roll No:", "Issued By (Emp ID):"]
    entries = []
    y = 0.28
    for text in labels:
        Label(displayFrame, text=text, font=("Arial", 13, "bold"), bg="white").place(relx=0.15, rely=y)
        ent = Entry(displayFrame, font=("Arial", 13))
        ent.place(relx=0.42, rely=y, relwidth=0.42)
        entries.append(ent)
        y += 0.14

    if current_user_id and current_user_role == "Admin Staff":
        entries[2].insert(0, current_user_id)

    Button(
        displayFrame,
        text="ISSUE BOOK",
        font=("Arial", 12, "bold"),
        command=lambda: issue(*entries),
    ).place(relx=0.35, rely=0.72, relwidth=0.3, relheight=0.07)


def Return(bid_ent):
    """Return a book to the library, updating status and removing the issue record."""
    bid = bid_ent.get().strip()
    if not bid:
        messagebox.showwarning("Input Error", "Please enter a Book ID.")
        return

    try:
        cur.execute("SELECT bid FROM issuedetail WHERE bid = ?", (bid,))
        if not cur.fetchone():
            messagebox.showerror("Error", f"Book ID '{bid}' is not currently issued.")
            return
        cur.execute("DELETE FROM issuedetail WHERE bid = ?", (bid,))
        cur.execute("UPDATE books SET status = 'Available' WHERE bid = ?", (bid,))
        con.commit()
        messagebox.showinfo("Success", f"Book '{bid}' returned successfully!")
        bid_ent.delete(0, END)
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not return book: {e}")


def ReturnBook():
    """Switch UI to the 'Return Book' form."""
    clear_display_frame()
    Label(displayFrame, text="Return Book", font=("Times New Roman", 22, "bold"), bg="white").place(
        relx=0.5, rely=0.15, anchor=CENTER
    )
    Label(displayFrame, text="Book ID:", font=("Arial", 13, "bold"), bg="white").place(relx=0.2, rely=0.38)
    bid_ent = Entry(displayFrame, font=("Arial", 13))
    bid_ent.place(relx=0.38, rely=0.38, relwidth=0.4)

    Button(
        displayFrame,
        text="RETURN",
        font=("Arial", 12, "bold"),
        command=lambda: Return(bid_ent),
    ).place(relx=0.35, rely=0.55, relwidth=0.3, relheight=0.07)


def search(subj_ent, tree):
    """Search for books by subject and display results in a table."""
    subject = subj_ent.get().strip()
    for item in tree.get_children():
        tree.delete(item)

    if not subject:
        messagebox.showwarning("Input Error", "Please enter a subject keyword to search.")
        return

    try:
        cur.execute(
            "SELECT bid, title, subject, author, status FROM books WHERE LOWER(subject) LIKE LOWER(?)",
            (f"%{subject}%",),
        )
        rows = cur.fetchall()
        if not rows:
            messagebox.showinfo("No Results", f"No books found matching subject '{subject}'.")
        for row in rows:
            tree.insert("", END, values=row)
    except Exception as e:
        messagebox.showerror("Database Error", f"Search error: {e}")


def searchBook():
    """Switch UI to the 'Search Book' form."""
    clear_display_frame()
    Label(displayFrame, text="Search Book by Subject", font=("Times New Roman", 22, "bold"), bg="white").place(
        relx=0.5, rely=0.08, anchor=CENTER
    )

    Label(displayFrame, text="Subject:", font=("Arial", 12, "bold"), bg="white").place(relx=0.1, rely=0.16)
    subj_ent = Entry(displayFrame, font=("Arial", 12))
    subj_ent.place(relx=0.25, rely=0.16, relwidth=0.45)

    cols = ("Book ID", "Title", "Subject", "Author", "Status")
    tree = ttk.Treeview(displayFrame, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=115, anchor=CENTER)
    tree.place(relx=0.05, rely=0.26, relwidth=0.9, relheight=0.66)

    Button(
        displayFrame,
        text="SEARCH",
        font=("Arial", 11, "bold"),
        command=lambda: search(subj_ent, tree),
    ).place(relx=0.73, rely=0.155, relwidth=0.2)


def View():
    """Display all books in the library in a table format."""
    clear_display_frame()
    Label(displayFrame, text="View All Books", font=("Times New Roman", 22, "bold"), bg="white").place(
        relx=0.5, rely=0.08, anchor=CENTER
    )

    cols = ("Book ID", "Title", "Subject", "Author", "Status")
    tree = ttk.Treeview(displayFrame, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, width=115, anchor=CENTER)

    try:
        cur.execute("SELECT bid, title, subject, author, status FROM books")
        for row in cur.fetchall():
            tree.insert("", END, values=row)
    except Exception as e:
        messagebox.showerror("Database Error", f"Could not load books: {e}")

    tree.place(relx=0.05, rely=0.16, relwidth=0.9, relheight=0.76)


# ------------------- GUI Layout Section -------------------

headingFrame = Frame(root, bd=10, relief=RIDGE)
headingFrame.place(relx=0, rely=0, relwidth=1, relheight=0.2)
heading = Label(headingFrame, font=("Times New Roman", 40, "bold"), text="Library Management System")
heading.place(relx=0.02, rely=0.2)

moduleFrame = Frame(root, bd=10, relief=RIDGE)
moduleFrame.place(relx=0, rely=0.2, relwidth=0.2, relheight=0.8)
headingLabel = Label(moduleFrame, text="MENU", font=("Times New Roman", 26, "bold"))
headingLabel.place(relx=0, rely=0, relwidth=1, relheight=0.15)

dFrame = Frame(root, bd=10, relief=RIDGE)
dFrame.place(relx=0.2, rely=0.2, relwidth=0.8, relheight=0.8)
displayFrame = Frame(dFrame, bd=10, relief=SOLID, bg="white")
displayFrame.place(relx=0.1, rely=0.05, relwidth=0.8, relheight=0.9)

# Login and Registration UI
lb1 = Label(headingFrame, text="Unique ID:", font=("Arial", 12, "bold"))
lb1.place(relx=0.63, rely=0.01)
ent1 = Entry(headingFrame, font=("Arial", 12, "bold"))
ent1.place(relx=0.7, rely=0.01, relwidth=0.15)

lb2 = Label(headingFrame, text="Name:", font=("Arial", 12, "bold"))
lb2.place(relx=0.63, rely=0.25)
ent2 = Entry(headingFrame, font=("Arial", 12, "bold"))
ent2.place(relx=0.7, rely=0.25, relwidth=0.15)

lb3 = Label(headingFrame, text="Password:", font=("Arial", 12, "bold"))
lb3.place(relx=0.63, rely=0.48)
ent3 = Entry(headingFrame, font=("Arial", 12, "bold"), show="\u2022")
ent3.place(relx=0.7, rely=0.48, relwidth=0.15)

lb4 = Label(headingFrame, text="Role:", font=("Arial", 12, "bold"))
lb4.place(relx=0.63, rely=0.73)
ent4 = ttk.Combobox(headingFrame, font=("Arial", 12, "bold"), state="readonly", width=23)
ent4["values"] = ("", "Admin Staff", "Student")
ent4.current(0)
ent4.place(relx=0.7, rely=0.73, relwidth=0.15)

loginBtn = Button(headingFrame, text="LOGIN", font=("Arial", 10, "bold"), command=gettingLoginDetails)
loginBtn.place(relx=0.87, rely=0.4, relwidth=0.1)
regBtn = Button(headingFrame, text="REGISTER", font=("Arial", 10, "bold"), command=gettingDetails)
regBtn.place(relx=0.87, rely=0.1, relwidth=0.1)

# Initialize main menu
Menu()

# Start the Tkinter main loop
root.mainloop()
