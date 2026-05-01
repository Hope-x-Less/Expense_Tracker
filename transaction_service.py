from datetime import datetime
from typing import Mapping, Optional

from database import get_database_connection


def parse_transaction_form_data(form_data: Mapping[str, str]) -> tuple[Optional[dict], Optional[str]]:
    """Validate and normalize form input before inserting into the database."""
    title = form_data.get("title", "").strip()
    amount_text = form_data.get("amount", "").strip()
    category = form_data.get("category", "").strip()
    transaction_type = form_data.get("type", "").strip().lower()
    transaction_date = form_data.get("date", "").strip()

    if not title or not amount_text or not category or not transaction_date:
        return None, "Please fill in all transaction fields."

    if transaction_type not in {"income", "expense"}:
        return None, "Please choose a valid transaction type."

    try:
        amount = float(amount_text)
    except ValueError:
        return None, "Amount must be a valid number."

    if amount <= 0:
        return None, "Amount must be greater than zero."

    if not is_valid_iso_date(transaction_date):
        return None, "Please enter a valid date in YYYY-MM-DD format."

    return (
        {
            "title": title,
            "amount": amount,
            "category": category,
            "type": transaction_type,
            "date": transaction_date,
        },
        None,
    )


def is_valid_iso_date(raw_date: str) -> bool:
    """Check if a date string is in ISO format YYYY-MM-DD."""
    try:
        datetime.strptime(raw_date, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def normalize_sort_order(sort_order: str) -> str:
    """Allow only supported sort values."""
    if sort_order == "oldest":
        return "oldest"
    return "newest"


def create_transaction(transaction_data: dict):
    """Insert one transaction record."""
    with get_database_connection() as connection:
        connection.execute(
            """
            INSERT INTO transactions (title, amount, category, type, date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                transaction_data["title"],
                transaction_data["amount"],
                transaction_data["category"],
                transaction_data["type"],
                transaction_data["date"],
            ),
        )


def fetch_all_transactions(
    category_filter: Optional[str] = None,
    sort_order: str = "newest",
):
    """Return transactions with optional category filtering and date sorting."""
    safe_sort_order = normalize_sort_order(sort_order)
    order_by_clause = "date DESC, id DESC" if safe_sort_order == "newest" else "date ASC, id ASC"

    query = "SELECT * FROM transactions"
    parameters: list = []

    # Build SQL in small steps to keep filtering and sorting easy to read.
    if category_filter:
        query += " WHERE category = ?"
        parameters.append(category_filter)

    query += f" ORDER BY {order_by_clause}"

    with get_database_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()

    return [build_transaction_view_model(row) for row in rows]


def fetch_available_categories() -> list[str]:
    """Return unique category names for filter dropdowns."""
    with get_database_connection() as connection:
        rows = connection.execute(
            "SELECT DISTINCT category FROM transactions ORDER BY category COLLATE NOCASE ASC"
        ).fetchall()

    return [row["category"] for row in rows]


def build_transaction_view_model(transaction_row) -> dict:
    """Add display-focused fields to a transaction row."""
    category_name = transaction_row["category"]
    raw_date = transaction_row["date"]

    return {
        "id": transaction_row["id"],
        "title": transaction_row["title"],
        "amount": float(transaction_row["amount"]),
        "category": category_name,
        "type": transaction_row["type"],
        "date": raw_date,
        "display_date": format_date_for_display(raw_date),
        "category_icon": get_category_icon_class(category_name),
    }


def format_date_for_display(raw_date: str) -> str:
    """Format YYYY-MM-DD into a readable form for the table."""
    try:
        parsed_date = datetime.strptime(raw_date, "%Y-%m-%d")
        return parsed_date.strftime("%b %d, %Y")
    except ValueError:
        return raw_date


def get_category_icon_class(category_name: str) -> str:
    """Map category keywords to Bootstrap icon classes."""
    normalized_category = category_name.strip().lower()

    if any(keyword in normalized_category for keyword in ("salary", "work", "freelance", "job")):
        return "bi-briefcase"
    if any(keyword in normalized_category for keyword in ("food", "grocer", "restaurant", "dining")):
        return "bi-cup-hot"
    if any(keyword in normalized_category for keyword in ("home", "rent", "housing")):
        return "bi-house-door"
    if any(keyword in normalized_category for keyword in ("travel", "transport", "fuel", "car")):
        return "bi-car-front"
    if any(keyword in normalized_category for keyword in ("health", "medical", "doctor", "pharmacy")):
        return "bi-heart-pulse"
    if any(keyword in normalized_category for keyword in ("shop", "shopping", "clothes", "fashion")):
        return "bi-bag"
    if any(keyword in normalized_category for keyword in ("bill", "utility", "electric", "internet", "water")):
        return "bi-lightning-charge"
    if any(keyword in normalized_category for keyword in ("entertainment", "movie", "music", "game")):
        return "bi-controller"

    return "bi-tag"


def calculate_financial_summary() -> dict:
    """Compute total income, total expense, and current balance."""
    with get_database_connection() as connection:
        totals_row = connection.execute(
            """
            SELECT
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS total_income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS total_expense
            FROM transactions
            """
        ).fetchone()

    total_income = float(totals_row["total_income"])
    total_expense = float(totals_row["total_expense"])
    current_balance = total_income - total_expense

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "current_balance": current_balance,
    }


def fetch_expense_category_breakdown() -> dict:
    """Return expense totals grouped by category for the pie chart."""
    with get_database_connection() as connection:
        rows = connection.execute(
            """
            SELECT category, SUM(amount) AS total_amount
            FROM transactions
            WHERE type = 'expense'
            GROUP BY category
            ORDER BY total_amount DESC
            """
        ).fetchall()

    category_labels = [row["category"] for row in rows]
    category_totals = [float(row["total_amount"]) for row in rows]

    return {
        "labels": category_labels,
        "values": category_totals,
    }


def build_income_expense_chart_data(total_income: float, total_expense: float) -> dict:
    """Return bar chart data for income vs expenses."""
    return {
        "labels": ["Income", "Expenses"],
        "values": [total_income, total_expense],
    }


def delete_transaction_by_id(transaction_id: int) -> bool:
    """Delete one transaction by id and return whether it existed."""
    with get_database_connection() as connection:
        delete_cursor = connection.execute("DELETE FROM transactions WHERE id = ?", (transaction_id,))

    return delete_cursor.rowcount > 0
