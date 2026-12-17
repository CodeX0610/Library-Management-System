# 📚 Library Management System (LMS)

A **Library Management System** built with **Python Tkinter** for the GUI and **SQLite** for the backend database.  
This application allows **Admin Staff** and **Students** to manage library operations through a user-friendly, cross-platform interface with persistent storage and secure authentication.

---

## ✨ Key Features
- **Role-Based Access Control:** Separate permissions for **Admin Staff** (full management) and **Students** (view and search).
- **Secure Authentication:** Salted `PBKDF2-HMAC-SHA256` password hashing and parameterized SQLite queries to prevent SQL injection.
- **Cross-Platform Support:** Automatically resolves database paths (`~/Documents/Library Database/mydatabase.db`), window maximization, and `ttk` themes across Windows, macOS, and Linux.
- **Book Management:** Add, delete, view, search by subject, issue, and return books with live status tracking.

---

## 🗄️ Database Schema
The system uses **SQLite** stored at `~/Documents/Library Database/mydatabase.db` with the following tables:

| Table Name    | Purpose                                        |
|---------------|------------------------------------------------|
| `empdetail`   | Employee/Admin staff credentials (hashed)      |
| `studetail`   | Student credentials (hashed)                   |
| `books`       | Book records (ID, Title, Subject, Author, Status) |
| `issuedetail` | Issued book records linked to students & staff |

---

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.x
- Tkinter (pre-installed on Windows/macOS; on Debian/Ubuntu Linux run `sudo apt install python3-tk`)
- SQLite3 (bundled with Python)

### Steps
```bash
# Clone the repository
git clone https://github.com/CodeX0610/Library-Management-System.git

# Navigate into the project directory
cd Library-Management-System

# Run the application
python LMS.py
```

---

## 🚀 Usage
- ▶️ **Launch the application:**
  ```bash
  python LMS.py
  ```
- 📝 **Register:** Sign up as **Admin Staff** or **Student** using the top bar.
- 🔑 **Login:** Enter your Unique ID, Password, and Role to access the system.
- 📚 **Library Operations:**
  - **Admin Staff:** Add, delete, view, search, issue, return books, and view issued book records.
  - **Students:** View all books and search books by subject.
- 🚪 **Logout:** End your session securely when finished.

---

## 🧑‍💻 Author
- **CodeX0610**

---

## 🤝 Contributing
Contributions are welcome!
1. Fork the repository
2. Create a new branch (`feature-xyz`)
3. Commit your changes
4. Open a Pull Request

---

## 📜 License
This project is licensed under the [MIT License](LICENSE).  
You are free to use, modify, and distribute this software with attribution.