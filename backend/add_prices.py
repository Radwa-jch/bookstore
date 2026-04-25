#!/usr/bin/env python3
"""
Add prices to books missing price in the database.
This script will set a price for any book where `price` is NULL.

Usage:
  python add_prices.py [--db path/to/database.db] [--base 8.0]

Price formula (defaults):
  price = base + category_modifier + rating * 0.5

Category modifiers can be tuned in the `CAT_MOD` mapping.
"""
import sqlite3
import argparse
import os

CAT_MOD = {
    'science': 2.0,
    'mathematics': 1.5,
    'maths': 1.5,
    'romance': 0.5,
    'technology': 2.5,
    'self_help': 1.0,
    'short_stories': 0.8,
}

def compute_price(base, category, rating):
    mod = CAT_MOD.get((category or '').lower(), 0.0)
    r = float(rating) if rating is not None else 0.0
    return round(base + mod + r * 0.5, 2)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--db', default='database.db', help='Path to sqlite DB')
    parser.add_argument('--base', type=float, default=8.0, help='Base price to use')
    args = parser.parse_args()

    db_path = os.path.abspath(args.db)
    if not os.path.exists(db_path):
        print('DB not found:', db_path)
        return

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    # Find books with price null or 0
    cur.execute("SELECT id, title, author, price, category, rating FROM books WHERE price IS NULL OR price = 0")
    rows = cur.fetchall()
    if not rows:
        print('No books with missing prices found.')
        conn.close()
        return

    print(f'Found {len(rows)} books missing price')
    updated = 0
    for r in rows:
        price = compute_price(args.base, r['category'], r['rating'])
        cur.execute('UPDATE books SET price = ? WHERE id = ?', (price, r['id']))
        updated += 1
        print(f'Updated {r["id"]}: {r["title"]} by {r["author"]} -> price {price}')

    conn.commit()
    conn.close()
    print(f'Updated {updated} records')

if __name__ == '__main__':
    main()
