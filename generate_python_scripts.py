"""
Generator script: reads all markdown files in 'Meaning Tables/' and creates
a corresponding Python script in 'Python Scripts/' for each table.
"""

import os
import re
import textwrap

MEANING_TABLES_DIR = os.path.join(os.path.dirname(__file__), "Meaning Tables")
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "Python Scripts")


def parse_tables_from_md(filepath):
    """Parse a Meaning Tables markdown file and return a list of (table_name, entries) tuples."""
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    tables = []
    # Split on ## headers to find each table section
    sections = re.split(r"^## (.+)$", content, flags=re.MULTILINE)
    # sections[0] is text before first ##, then alternating name/body pairs
    for i in range(1, len(sections), 2):
        table_name = sections[i].strip()
        body = sections[i + 1] if i + 1 < len(sections) else ""

        entries = []
        for line in body.splitlines():
            line = line.strip()
            # Skip header rows, separator rows, empty lines, and block-id lines (^...)
            if not line or line.startswith("^") or line.startswith("| ---") or line.startswith("| -"):
                continue
            if line.startswith("|"):
                # Check if this is the header row with "Result"
                cell = line.strip("|").strip()
                if cell.lower() == "result":
                    continue
                entries.append(cell)

        if entries:
            tables.append((table_name, entries))

    return tables


def sanitize_filename(name):
    """Convert a table name to a Python-safe filename."""
    name = name.lower()
    name = name.replace("&", "and")
    name = re.sub(r"[^\w\s]", "", name)
    name = re.sub(r"\s+", "_", name.strip())
    return name + ".py"


def sanitize_var_name(name):
    """Convert a table name to a Python-safe variable name."""
    name = name.lower()
    name = name.replace("&", "and")
    name = re.sub(r"[^\w\s]", "", name)
    name = re.sub(r"\s+", "_", name.strip())
    return name


def generate_script(tables, md_filename):
    """Generate Python script content for one or more tables."""
    lines = []
    lines.append('"""')
    lines.append(f"Random table roller for: {md_filename}")
    lines.append(f"Auto-generated from Meaning Tables.")
    lines.append('"""')
    lines.append("")
    lines.append("import random")
    lines.append("")

    roll_funcs = []

    for table_name, entries in tables:
        var_name = sanitize_var_name(table_name)
        # Build the list literal
        lines.append(f"{var_name.upper()} = [")
        for entry in entries:
            escaped = entry.replace("\\", "\\\\").replace('"', '\\"')
            lines.append(f'    "{escaped}",')
        lines.append("]")
        lines.append("")

        func_name = f"roll_{var_name}" if len(tables) > 1 else "roll"
        lines.append("")
        lines.append(f"def {func_name}():")
        lines.append(f'    """Roll a random result from the {table_name} table."""')
        lines.append(f"    return random.choice({var_name.upper()})")
        lines.append("")
        roll_funcs.append((func_name, table_name))

    # Main block
    lines.append("")
    lines.append('if __name__ == "__main__":')
    for func_name, table_name in roll_funcs:
        if len(roll_funcs) > 1:
            lines.append(f'    print(f"{table_name}: {{{func_name}()}}")')
        else:
            lines.append(f'    print({func_name}())')

    return "\n".join(lines) + "\n"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    md_files = sorted(
        f for f in os.listdir(MEANING_TABLES_DIR)
        if f.endswith(".md")
    )

    created = 0
    skipped = 0

    for md_file in md_files:
        filepath = os.path.join(MEANING_TABLES_DIR, md_file)
        tables = parse_tables_from_md(filepath)

        if not tables:
            print(f"  SKIP (no tables): {md_file}")
            skipped += 1
            continue

        py_filename = sanitize_filename(os.path.splitext(md_file)[0])
        script_content = generate_script(tables, md_file)

        out_path = os.path.join(OUTPUT_DIR, py_filename)
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(script_content)

        total_entries = sum(len(e) for _, e in tables)
        print(f"  CREATE: {py_filename} ({len(tables)} table(s), {total_entries} entries)")
        created += 1

    print(f"\nDone! Created {created} scripts, skipped {skipped} files.")
    print(f"Output directory: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
