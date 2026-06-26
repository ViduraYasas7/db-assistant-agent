import csv
import os
import sqlite3
from datetime import datetime

DB_PATH = "business.db"


class ReportExporter:
    """Handles exporting query results to CSV and plain-text report formats."""

    def __init__(self):
        self.export_dir = "exports"
        os.makedirs(self.export_dir, exist_ok=True)
        print("Exporter ready. Saving to: exports/")

    # ──────────────────────────────────────────
    # EXPORT: CSV
    # ──────────────────────────────────────────

    def export_csv(self, filename: str, sql: str):
        """Export a SELECT query result to a timestamped CSV file."""
        if not sql.strip().upper().startswith("SELECT"):
            return "Error: Only SELECT queries allowed for safety."

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(sql)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            conn.close()

            # Strip .csv if present, then add timestamp + extension
            base = filename[:-4] if filename.lower().endswith(".csv") else filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            final_filename = f"{base}_{timestamp}.csv"
            filepath = os.path.join(self.export_dir, final_filename)

            with open(filepath, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(columns)
                writer.writerows(rows)

            return f"Exported {len(rows)} rows to exports/{final_filename}"

        except Exception as e:
            return f"Error exporting CSV: {str(e)}"

    # ──────────────────────────────────────────
    # EXPORT: Plain Text Report
    # ──────────────────────────────────────────

    def export_text_report(self, title: str, sql: str):
        """Export a SELECT query result to a formatted plain-text report file."""
        if not sql.strip().upper().startswith("SELECT"):
            return "Error: Only SELECT queries allowed for safety."

        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            cursor.execute(sql)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            conn.close()

            now = datetime.now()
            date_str = now.strftime("%Y%m%d")
            generated_at = now.strftime("%Y-%m-%d %H:%M:%S")

            # Calculate column widths for alignment
            col_widths = [len(col) for col in columns]
            for row in rows:
                for i, val in enumerate(row):
                    col_widths[i] = max(col_widths[i], len(str(val)))

            def format_row(values):
                return "| " + " | ".join(str(v).ljust(col_widths[i]) for i, v in enumerate(values)) + " |"

            divider = "+-" + "-+-".join("-" * w for w in col_widths) + "-+"

            # Build report lines
            lines = []
            lines.append(title.upper())
            lines.append("=" * len(title))
            lines.append(f"Generated: {generated_at}")
            lines.append("")
            lines.append(divider)
            lines.append(format_row(columns))
            lines.append(divider)
            for row in rows:
                lines.append(format_row(row))
            lines.append(divider)
            lines.append(f"Total: {len(rows)} rows")

            report_text = "\n".join(lines)

            # Save to file
            filename = f"{title}_report_{date_str}.txt"
            filepath = os.path.join(self.export_dir, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(report_text)

            return filepath

        except Exception as e:
            return f"Error generating text report: {str(e)}"

    # ──────────────────────────────────────────
    # LIST EXPORTS
    # ──────────────────────────────────────────

    def list_exports(self):
        """List all files in the exports/ folder with their sizes."""
        try:
            files = os.listdir(self.export_dir)
            if not files:
                return "No exports yet."

            lines = ["Exported files:"]
            for fname in sorted(files):
                fpath = os.path.join(self.export_dir, fname)
                size_kb = os.path.getsize(fpath) / 1024
                lines.append(f"  {fname}  ({size_kb:.1f} KB)")

            return "\n".join(lines)

        except Exception as e:
            return f"Error listing exports: {str(e)}"


# ──────────────────────────────────────────────
# Quick test
# ──────────────────────────────────────────────
if __name__ == "__main__":
    exporter = ReportExporter()

    print()
    result = exporter.export_text_report("test", "SELECT * FROM customers")
    print(f"Text report saved to: {result}")

    print()
    print(exporter.list_exports())
