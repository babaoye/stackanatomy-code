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
    """Save a new expense. Category is like food, transport or rent."""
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


@mcp.prompt()
def monthly_review() -> str:
    """Ask the AI to review my spending."""
    return (
        "Call spending_summary, then give me three honest tips "
        "to spend less next month."
    )


if __name__ == "__main__":
    mcp.run()
