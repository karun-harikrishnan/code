from __future__ import annotations

import psycopg
from psycopg.rows import dict_row


def main() -> None:
    dsn = "host=localhost port=5432 dbname=sample_db user=admin password=admin"

    with psycopg.connect(dsn, row_factory=dict_row) as conn:
        with conn.cursor() as cur:
            print("Departments:")
            cur.execute("SELECT id, name, location FROM departments ORDER BY id;")
            departments = cur.fetchall()
            if departments:
                for row in departments:
                    print(f"  {row['id']}: {row['name']} ({row['location']})")
            else:
                print("  (no rows)")

            print("\nEmployees:")
            cur.execute(
                """
                SELECT e.id, e.name, e.role, e.salary, e.hired_at, d.name AS department
                FROM employees e
                LEFT JOIN departments d ON e.department_id = d.id
                ORDER BY e.id;
                """
            )
            employees = cur.fetchall()
            if employees:
                for row in employees:
                    print(
                        f"  {row['id']}: {row['name']} - {row['role']} | ${row['salary']} | "
                        f"{row['department'] or 'No department'} | hired {row['hired_at']}"
                    )
            else:
                print("  (no rows)")


if __name__ == "__main__":
    main()
