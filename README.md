# Secure To-Do List Application

## Project Overview

This application was developed for my Secure Application Programming Project. 

The purpose of this project is to demonstrate common web application vulnerabilities and how they can be mitigated through secure programming practices.

## Technologies Used

- Python
- Flask
- SQLite3
- HTML and CSS
- JavaScript
- Jinja2
- bcrypt
- Pytest
- OWASP ZAP

## Application Features

- User registration
- User authentication and logout
- Task creation
- Task viewing
- Task searching
- Task completion
- Task deletion
- Customisable dashboard greeting

## Branch Structure

The project is separated into three branches to support
the development and comparison of the different
application implementations.

- `main` - Functional baseline of the application.
- `insecure` - Implementation containing intentional
  vulnerabilities for controlled security demonstrations.
- `secure` - Implementation used to introduce and
  evaluate security countermeasures.

## Security Vulnerabilities

The insecure implementation demonstrates the following vulnerabilities:

- SQL Injection
- Reflected Cross-Site Scripting (XSS)
- Stored Cross-Site Scripting (XSS)
- DOM-Based Cross-Site Scripting (XSS)
- Sensitive Data Exposure through plaintext password storage

## Security Mitigations

The secure implementation incorporates:

- Parameterised SQL queries
- Jinja2 output escaping
- Safe DOM manipulation using textContent
- bcrypt password hashing
- Task ownership checks
- Input validation
- Session management
- Security logging and log rotation

## Installation and Configuration

### Prerequisites

- Python 3.10 or later
- Git
- A web browser

### 1. Clone the Repository

```bash
git clone https://github.com/MystrY07/Secure-CA-Main.git
cd Secure-CA-Main
```

### 2. Select an Implementation

To run the secure version:

```bash
git checkout secure
```

To run the insecure version:

```bash
git checkout insecure
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

Alternatively, using Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the Application

```bash
python app.py
```

Open the following address in a web browser:

http://127.0.0.1:5000/register

The database is initialised automatically when the application is started.

Register an account and log in to access the task dashboard.

## Database Configuration

SQLite is used to store user accounts and tasks.

Each branch uses a separate database file:

main = todo.db
insecure = todo_insecure.db
secure = todo_secure.db

Database files are excluded from version control through the .gitignore file.

Separate accounts should be registered for each implementation.

## Automated Testing

Automated tests are available on the secure branch and were implemented using Pytest.

To execute the tests, switch to the secure branch, install its dependencies and run:

```bash
python -m pytest -v
```

The test suite contains 21 automated tests covering functionality and security.

Temporary databases are used during testing to avoid modifying the application's existing database.

DOM-Based XSS was evaluated separately through manual browser testing.

OWASP ZAP was also used for Dynamic Application Security Testing (DAST).

## Security Logging

The secure version records security-related events in security.log.

Logged events include:

- Successful registrations
- Duplicate registration attempts
- Successful and failed login attempts
- Unauthenticated access attempts
- Unsuccessful task completion and deletion requests
- User logout

Log rotation is implemented to prevent excessive growth of log files.

Security logs are excluded from version control.

## Project Management

GitHub Issues and incremental commits were used to track the development, implementation and testing of the application.

## Disclaimer

The insecure version of this application contains intentional security vulnerabilities and is intended for educational purposes only.

Both implementations are designed for local testing using fictional user data. The insecure version should not be deployed to a public environment.

## Author

Andrei Orprecio

National College of Ireland

BSc (Hons) in Computing

Secure Application Programming
