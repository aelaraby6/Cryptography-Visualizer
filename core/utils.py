def clean_text(text):
    """Uppercase, keep only the letters A-Z."""
    return "".join(c for c in text.upper() if "A" <= c <= "Z")


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def mod_inverse(a, m):
    """Return x such that (a * x) % m == 1, or None if it does not exist."""
    for x in range(1, m):
        if (a * x) % m == 1:
            return x
    return None


def format_table(rows):
    """Turn a list of rows into aligned text. The first row is the header."""
    if not rows:
        return ""
    widths = [max(len(str(row[i])) for row in rows) for i in range(len(rows[0]))]
    lines = []
    for r, row in enumerate(rows):
        lines.append("  ".join(str(cell).ljust(widths[i]) for i, cell in enumerate(row)))
        if r == 0:
            lines.append("  ".join("-" * w for w in widths))
    return "\n".join(lines)
