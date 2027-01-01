from mcp.server.mcpserver import MCPServer
import sqlite3
from datetime import date

mcp = MCPServer("Expense Tracker")
db = sqlite3.connect("expenses.db", check_same_thread=False)
db.execute(
    "CREATE TABLE IF NOT EXISTS expenses "
    "(id INTEGER PRIMARY KEY, day TEXT, amount REAL, category TEXT, note TEXT)"
)


@mcp.tool()
def add_expense(amount: float, category: str, note: str = "") -> str:
    """Save a new expense.

    Category must be one of: food, transport, rent, fun, other.
    Groceries and restaurants count as food.
    """
    db.execute(
        "INSERT INTO expenses (day, amount, category, note) VALUES (?, ?, ?, ?)",
        (date.today().isoformat(), amount, category.lower(), note),
    )
    db.commit()
    return f"Saved {amount:.2f} for {category}"


@mcp.tool()
def list_expenses(limit: int = 10) -> list[dict]:
    """Show the most recent expenses."""
    rows = db.execute(
        "SELECT day, amount, category, note FROM expenses ORDER BY id DESC LIMIT ?",
        (limit,),
    ).fetchall()
    return [
        {"day": d, "amount": a, "category": c, "note": n} for d, a, c, n in rows
    ]


@mcp.tool()
def spending_summary() -> dict:
    """Total spent per category, biggest first."""
    rows = db.execute(
        "SELECT category, SUM(amount) FROM expenses "
        "GROUP BY category ORDER BY 2 DESC"
    ).fetchall()
    return {category: round(total, 2) for category, total in rows}


db.execute("CREATE TABLE IF NOT EXISTS budgets (category TEXT PRIMARY KEY, limit_ REAL)")


@mcp.tool()
def set_budget(category: str, monthly_limit: float) -> str:
    """Set a monthly spending limit for a category."""
    db.execute(
        "INSERT OR REPLACE INTO budgets VALUES (?, ?)",
        (category.lower(), monthly_limit),
    )
    db.commit()
    return f"Budget for {category} set to {monthly_limit:.2f}"


@mcp.tool()
def check_budgets() -> list[dict]:
    """Compare this month's spending with each budget."""
    month = date.today().strftime("%Y-%m")
    rows = db.execute(
        "SELECT b.category, b.limit_, COALESCE(SUM(e.amount), 0) FROM budgets b "
        "LEFT JOIN expenses e ON e.category = b.category AND e.day LIKE ? "
        "GROUP BY b.category",
        (month + "%",),
    ).fetchall()
    return [
        {"category": c, "limit": lim, "spent": round(s, 2), "left": round(lim - s, 2)}
        for c, lim, s in rows
    ]


@mcp.prompt()
def monthly_review() -> str:
    """Ask the AI to review my spending."""
    return (
        "Call spending_summary, then give me three honest tips "
        "to spend less next month."
    )


if __name__ == "__main__":
    mcp.run()
