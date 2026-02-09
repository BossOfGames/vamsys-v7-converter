#!/usr/bin/env python3
"""
Fix vAMSYS CSV times

Reads a vAMSYS routes CSV and ensures the "Departure Time (HHMM)" and
"Arrival Time (HHMM)" columns are in 4-digit HHMM format. Excel sometimes
strips leading zeroes when exporting numeric columns (e.g. 0720 -> 720).

Usage:
  python fix_vamsys.py <input.csv> [output.csv]

If output file is not provided the script will write to
<input>_fixed.csv.
"""

import csv
import sys
import os
from typing import Optional


def normalize_time(value: Optional[str]) -> str:
    """Normalize a time value to 4-digit HHMM string.

    Rules / heuristics:
    - Empty/blank -> empty string
    - If the string contains non-digits (colon, dot) those are stripped
      and the numeric portion is used.
    - If resulting digits length == 1 or 2 -> treat as hour and append '00'
      (e.g. '7' -> '0700', '12' -> '1200').
    - If length == 3 -> pad left with one zero (e.g. '720' -> '0720').
    - If length >= 4 -> use the last 4 digits if there are extra digits,
      otherwise left-pad to 4 digits.
    - If value contains no digits, return original trimmed value.
    """
    if value is None:
        return ''

    s = str(value).strip()
    if s == '':
        return ''

    # Remove common separators and whitespace, keep only digits
    # but first handle formats like '07:20' or '7:20'
    # Convert floats like '720.0' by taking integer part
    if '.' in s:
        # take part before decimal (handles '720.0')
        s = s.split('.', 1)[0]

    # Keep only digits
    digits = ''.join(ch for ch in s if ch.isdigit())

    if digits == '':
        # nothing we can normalize (e.g. words). Return trimmed original.
        return s

    if len(digits) <= 2:
        # hours only
        return digits.zfill(2) + '00'
    if len(digits) == 3:
        return digits.zfill(4)
    # len >= 4
    if len(digits) == 4:
        return digits
    # More than 4 digits, take the last 4 as a best-effort fallback
    return digits[-4:]


def fix_file(input_path: str, output_path: str) -> None:
    if not os.path.exists(input_path):
        print(f"Input file not found: {input_path}")
        sys.exit(2)

    changed = 0
    total = 0

    with open(input_path, 'r', encoding='utf-8', newline='') as inf:
        reader = csv.DictReader(inf)
        fieldnames = reader.fieldnames
        if not fieldnames:
            print('Input CSV has no header')
            sys.exit(3)

        # Determine the exact header names used in convert script
        dep_col = 'Departure Time (HHMM)'
        arr_col = 'Arrival Time (HHMM)'

        # If the file uses different capitalization/spacing, try a case-insensitive match
        def find_col(name):
            for fn in fieldnames:
                if fn.strip().lower() == name.strip().lower():
                    return fn
            return None

        dep_actual = find_col(dep_col) or dep_col
        arr_actual = find_col(arr_col) or arr_col

        with open(output_path, 'w', encoding='utf-8', newline='') as outf:
            writer = csv.DictWriter(outf, fieldnames=fieldnames)
            writer.writeheader()

            for row in reader:
                total += 1

                # Only try to normalize if the column exists in the row
                if dep_actual in row:
                    orig = row.get(dep_actual, '')
                    norm = normalize_time(orig)
                    if norm != (orig or '').strip():
                        row[dep_actual] = norm
                        changed += 1

                if arr_actual in row:
                    orig = row.get(arr_actual, '')
                    norm = normalize_time(orig)
                    if norm != (orig or '').strip():
                        row[arr_actual] = norm
                        changed += 1

                writer.writerow(row)

    print(f'Processed {total} rows, applied {changed} time normalizations')
    print(f'Output written to: {output_path}')


def main(argv):
    if len(argv) < 2:
        print('Usage: python fix_vamsys.py <input.csv> [output.csv]')
        sys.exit(1)

    input_path = argv[1]
    if len(argv) >= 3:
        output_path = argv[2]
    else:
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_fixed{ext or '.csv'}"

    fix_file(input_path, output_path)


if __name__ == '__main__':
    main(sys.argv)
