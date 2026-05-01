"""Expense Tracker Flask app."""

# pyright: reportMissingImports=false

from datetime import date

from flask import Flask, flash, redirect, render_template, request, url_for

from database import initialize_database
from transaction_service import (
    build_income_expense_chart_data,
    calculate_financial_summary,
    create_transaction,
    delete_transaction_by_id,
    fetch_available_categories,
    fetch_expense_category_breakdown,
    fetch_all_transactions,
    normalize_sort_order,
    parse_transaction_form_data,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "expense-tracker-dev-key"


def build_index_url(selected_category: str, selected_sort: str) -> str:
    """Build a stable redirect URL that keeps current list controls."""
    safe_sort = normalize_sort_order(selected_sort)
    safe_category = selected_category.strip() if selected_category else "all"

    if safe_category.lower() == "all":
        return url_for("index", sort=safe_sort)

    return url_for("index", category=safe_category, sort=safe_sort)


@app.route("/", methods=["GET"])
def index():
    """Display all transactions and calculated totals."""
    selected_category = request.args.get("category", "all").strip()
    selected_sort = normalize_sort_order(request.args.get("sort", "newest").strip().lower())
    active_category_filter = None if selected_category.lower() == "all" else selected_category

    all_transactions = fetch_all_transactions(
        category_filter=active_category_filter,
        sort_order=selected_sort,
    )
    available_categories = fetch_available_categories()
    financial_summary = calculate_financial_summary()
    expense_category_data = fetch_expense_category_breakdown()
    income_expense_chart_data = build_income_expense_chart_data(
        financial_summary["total_income"],
        financial_summary["total_expense"],
    )

    return render_template(
        "index.html",
        transactions=all_transactions,
        total_income=financial_summary["total_income"],
        total_expense=financial_summary["total_expense"],
        balance=financial_summary["current_balance"],
        expense_category_chart=expense_category_data,
        income_expense_chart=income_expense_chart_data,
        categories=available_categories,
        selected_category=selected_category,
        selected_sort=selected_sort,
        today_iso=date.today().isoformat(),
        today_display=date.today().strftime("%b %d, %Y"),
    )


@app.route("/add", methods=["POST"])
def add_transaction():
    """Create a new transaction from submitted form data."""
    selected_category = request.form.get("return_category", "all")
    selected_sort = request.form.get("return_sort", "newest")

    transaction_data, validation_error = parse_transaction_form_data(request.form)
    if validation_error:
        flash(validation_error, "error")
        return redirect(build_index_url(selected_category, selected_sort))

    create_transaction(transaction_data)
    flash("Transaction added successfully.", "success")

    return redirect(build_index_url(selected_category, selected_sort))


@app.route("/delete/<int:transaction_id>", methods=["POST"])
def delete_transaction(transaction_id):
    """Delete a transaction record by id."""
    selected_category = request.form.get("return_category", "all")
    selected_sort = request.form.get("return_sort", "newest")

    was_deleted = delete_transaction_by_id(transaction_id)
    if was_deleted:
        flash("Transaction deleted.", "success")
    else:
        flash("Transaction not found.", "error")

    return redirect(build_index_url(selected_category, selected_sort))


# Initialize the database when the app starts.
initialize_database()

if __name__ == "__main__":
    app.run(debug=True)
