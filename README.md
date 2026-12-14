<div align="center">

# Python Repo Explorer

**A Streamlit app, with a secure login system, for exploring popular Python repositories on GitHub.**

[![Python](https://img.shields.io/badge/python-3.14-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Live App](https://python-repo-explorer.streamlit.app) · [Report a Bug](https://github.com/christalleroopnarain-cloud/CST1510_CW2/issues) · [GitHub Repo](https://github.com/christalleroopnarain-cloud/CST1510_CW2)

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

Python Repo Explorer allows you to search, filter and chart popular Python repositories by stars, forks and language. It is aimed at students and developers who want to discover popular Python projects to learn from or contribute to. The data is fetched from the GitHub API, cleaned with pandas and stored in a SQLite database.

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed, salted passwords
- **Account lockout** – 5 wrong passwords lock the account for 5 minutes
- **Password strength meter**  – live checklist of the password rules while registering
- **Role-based access**  – pages are protected by login, and the Manage page is for admins only
- **SQLite database** – full CRUD (add, edit, delete repos) using parameterised queries
- **Dashboard** – filter by language and minimum stars, with metrics and charts
- **Data page** – search any column, sort by stars, and download the results as CSV
- **External data** – fetched from the GitHub API with requests and cleaned with pandas
- **Automated tests**  –  9 pytest tests for validation, hashing, registration, login and lockout


## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.14 |
| Web app | Streamlit |
| Database | SQLite |
| Security | bcrypt |
| Data | pandas, requests |
| Testing     | pytest                 |
| Deployment | Streamlit Community Cloud |

## Getting Started

**Prerequisites:** Python 3.14 and Git.

```bash
git clone https://github.com/christalleroopnarain-cloud/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
.venv\Scripts\activate          
pip install -r requirements.txt
streamlit run main.py
```

`DATA/raw.csv` is included, so the app builds its database automatically on first run.
To fetch fresh data from the GitHub API instead:

```bash
python fetch_data.py               # download the data
python load_data.py                # load it into the database
```

### Making an admin
Register an account in the app, then run:

```bash
python make_admin.py <username>
```

Log out and back in to see the Manage page.

### Running the tests

```bash
python -m pytest
```

## Usage

1. **Register** a new account. The checklist and strength meter show which password rules are met. Then **log in**.
2. Open the **Data** page to search any column, sort by stars, and download the results as CSV.
3. Open the **Dashboard** to filter by language and minimum stars, and see the metrics and charts.
4. **Admins** can open the **Manage** page to add, edit or delete repos (see *Making an admin* above).

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-data.png" alt="Data page" width="400">


## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (log in / register / home)
├── pages/
│   ├── 1_Data.py        # Search, sort and download the repos
│   ├── 2_Dashboard.py   # Filters, metrics and charts
│   └── 3_Manage.py      # Admin-only: add, edit and delete repos
├── app_model/
│   ├── db.py            # Database connection
│   ├── schema.py        # Users table definition
│   ├── users.py         # Password checks, hashing, register, login, lockout
│   ├── records.py       # CRUD functions for the repos table
│   └── session.py       # Login memory and page guards
├── tests/
│   └── test_project.py  # 9 pytest tests
├── DATA/                # raw.csv (the database file is not committed)
├── docs/                # Screenshots used in this README
├── fetch_data.py        # Downloads data from the GitHub API
├── load_data.py         # Loads raw.csv into SQLite
├── make_admin.py        # Makes a user an admin from the terminal
├── requirements.txt
├── .gitignore
└── README.md
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- All SQL values use **parameterised queries**  (`?` placeholders) to prevent SQL injection.
- Column names can't use placeholders, so they are checked against the table's real columns (a **whitelist**) before any query runs.
- **Account lockout:** 5 wrong passwords lock the account for 5 minutes, to stop brute-force guessing.
- Failed logins show the same message ("Wrong username or password"), so attackers can't tell which usernames exist.
- Protected pages check `st.session_state` and stop logged-out users; the Manage page also checks for the **admin** role.
- The database file and `.env` are listed in `.gitignore`, so they are never pushed to GitHub.

## Deployment 

The app is live on **Streamlit Community Cloud**: [python-repo-explorer.streamlit.app](https://python-repo-explorer.streamlit.app)


To deploy your own copy on **Streamlit Community Cloud**:

1. Push the repository to GitHub.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and select `main.py`.
3. Streamlit installs everything in `requirements.txt`. No secrets are needed.

On startup, `main.py` builds the database from `DATA/raw.csv` if it doesn't exist yet.

**Note:** the live app has no admin account, so the Manage page can only be used when running locally. 

## Author

**Marie Hope Christalle Roopnarain** · M01125752 · [GitHub](https://github.com/christalleroopnarain-cloud)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [GitHub REST API](https://docs.github.com/en/rest) (public repository data)
- **Libraries:** [Streamlit](https://docs.streamlit.io/), [pandas](https://pandas.pydata.org/), [bcrypt](https://pypi.org/project/bcrypt/), [requests](https://requests.readthedocs.io/), [pytest](https://docs.pytest.org/)
- **Generative AI:** Claude (Anthropic) was used to plan the app's improvements, explain concepts, review my code, help debug errors, and suggest README wording. All code was written by me.
