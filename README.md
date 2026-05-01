# Expense Tracker

A lightweight Flask-based personal finance dashboard for tracking income and expenses, reviewing balances, and visualizing spending patterns by category.

## Features

- Add income and expense transactions through a simple form
- Filter transactions by category
- Sort transactions by newest or oldest first
- View total income, total expenses, and current balance
- See expense breakdowns and cash-flow charts
- Delete transactions when they are no longer needed
- Automatically creates the SQLite database on first run

## Tech Stack

- Python: application logic and backend server
- Flask: web framework and routing
- SQLite: local data storage
- Jinja2: HTML templating inside Flask templates
- HTML5: page structure and forms
- CSS3: layout and styling in the dashboard UI
- Chart.js: charts for category and balance visualization
- Bootstrap Icons: transaction category icons

## Folder Structure

- `app.py`: Flask entry point and route handlers
- `database.py`: SQLite connection and database initialization helpers
- `transaction_service.py`: transaction validation, queries, summaries, and chart data helpers
- `templates/`: Jinja2 HTML templates rendered by Flask
- `templates/index.html`: main dashboard page
- `static/`: static assets served by Flask
- `static/style.css`: application styles
- `database.db`: local SQLite database file created at runtime

This project stays intentionally small and flat so the current imports remain stable and the application remains easy to run.

## Installation

1. Clone the repository.
2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the required dependency:

   ```powershell
   pip install Flask
   ```

4. Start the application:

   ```powershell
   python app.py
   ```

5. Open the local address shown in the terminal, usually `http://127.0.0.1:5000`.

## Usage

- Add a transaction using the form on the left side of the dashboard.
- Choose whether the entry is income or expense, then set the date and category.
- Use the filter and sort controls above the transaction list to refine what is displayed.
- Review the summary cards and charts for a quick overview of your finances.
- Delete a transaction with the delete button in the table when needed.

## Notes

- If `database.db` does not exist, the app creates it automatically when you start the server.
- The charts load from CDN resources, so no front-end build step is required.
