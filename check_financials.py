"""
Check how many companies belong to the Financials sector.
"""

import sqlite3

DATABASE_PATH = "nifty100.db"


def main() -> None:
    """
    Count Financial companies.
    """

    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM sectors
        WHERE broad_sector = 'Financials'
        """
    )

    count = cursor.fetchone()[0]

    print(f"Financial companies: {count}")

    conn.close()


if __name__ == "__main__":
    main()