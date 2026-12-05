# PasswordGuard – Password Security Testing

**A Python-based Password Strength Checker and Security Analyzer**

PasswordGuard is a beginner-friendly cybersecurity web application developed to evaluate password strength, identify common password patterns, and provide recommendations for improving password security.

The application uses rule-based password analysis to help users understand password weaknesses and develop safer password practices. It also maintains a history of password analysis results using an SQLite database.

---

## 1. Project Overview

Passwords are an important part of digital security. Weak, short, and predictable passwords can increase the risk of unauthorized account access.

PasswordGuard provides a simple interface where users can enter a test password and receive an instant security assessment.

The application checks different password characteristics, calculates a security score, classifies password strength, and provides suggestions for improvement.

## 2. Features

- **Password Strength Analysis:** Evaluates password characteristics using predefined security rules.
- **Security Score:** Generates a score out of 100.
- **Strength Classification:** Categorizes passwords as Very Weak, Weak, Medium, Strong, or Very Strong.
- **Security Checklist:** Checks password length, uppercase letters, lowercase letters, numbers, and special characters.
- **Common Pattern Detection:** Identifies selected predictable password patterns.
- **Smart Recommendations:** Provides suggestions based on failed security checks.
- **Analysis History:** Stores previous analysis results in an SQLite database.
- **Custom User Interface:** Includes a responsive layout, custom branding, styled components, and a dedicated PasswordGuard logo.
- **Local Processing:** Analyzes passwords locally without sending them to external services.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application framework |
| SQLite | Database for analysis history |
| HTML | Website structure and components |
| CSS | Styling and responsive design |
| Regular Expressions | Password pattern and character checks |
| VS Code | Development environment |

## 4. Project Structure

```text
PasswordGuard/
│
├── app.py
│
├── database.py
│
├── passwordguard.db
│
├── app_backup.py
│
├── requirements.txt
│
├── assets/
│   └── logo.png
│
├── css/
│   └── style.css
│
└── venv/
```

### File Description

- `app.py` – Main Streamlit application, password analysis logic, and user interface.
- `database.py` – Handles database creation, saving analysis results, and retrieving history.
- `passwordguard.db` – SQLite database containing password analysis records.
- `style.css` – Contains website styling, colours, layouts, animations, and responsive design.
- `logo.png` – Custom PasswordGuard branding image.
- `requirements.txt` – Lists the Python dependencies required to run the project.
- `app_backup.py` – Backup of the earlier application version.

## 5. Installation and Setup

### Prerequisites

- Python 3.10 or later
- Visual Studio Code
- pip (Python package manager)

### Step 1: Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
```

Navigate into the project directory:

```bash
cd PasswordGuard
```

### Step 2: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 3: Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 4: Install Dependencies

```bash
pip install -r requirements.txt
```

If the requirements file has not been populated, install Streamlit directly:

```bash
pip install streamlit
```

### Step 5: Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your default browser. If it does not, visit:

```text
http://localhost:8501
```

## 6. Password Analysis Process

PasswordGuard follows a rule-based analysis process.

1. The user enters a test password.
2. The application checks its length and character composition.
3. Regular expressions are used to identify uppercase letters, lowercase letters, numbers, and special characters.
4. The application checks for selected common or predictable patterns.
5. A security score is calculated.
6. Password strength is classified.
7. Recommendations are displayed based on the analysis.

### Password Strength Categories

| Score | Classification |
|---|---|
| 0–20 | Very Weak |
| 21–40 | Weak |
| 41–60 | Medium |
| 61–80 | Strong |
| 81–100 | Very Strong |

These are project-defined educational categories and are not universal password-security standards.

## 7. Database Implementation

PasswordGuard uses SQLite to maintain a history of password analysis results.

The `analysis_history` table stores:

- Analysis ID
- Security score
- Password strength classification
- Number of checks passed
- Total number of checks
- Analysis date and time

**Privacy consideration:** The actual password is not stored in the database. Only the analysis results and related
