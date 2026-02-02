#!/usr/bin/env python3
"""
Formula Backtester
Backtest ROI prediction formulas against historical data.
"""

import sqlite3
import argparse
from dataclasses import dataclass
from typing import List, Tuple
from collections import defaultdict


@dataclass
class BacktestResult:
    """Backtest result for a formula."""
    name: str
    total_signals: int
    winners: int
    win_rate: float
    avg_roi: float
    best_roi: float
    worst_roi: float


class FormulaBacktester:
    """Backtest different formulas."""

    # Predefined formulas to test
    FORMULAS = {
        'refined': {
            'mcap_max': 10000,
            'age_min': 2,
            'age_max': 5,
            'bundler_max': 18,
            'holders_max': 350,
            'top10_min': 20,
        },
        'tier_s': {
            'mcap_max': 8000,
            'age_min': 2,
            'age_max': 5,
            'bundler_max': 18,
            'top10_min': 15,
        },
        'tier_b': {
            'mcap_max': 12000,
            'age_min': 2,
            'age_max': 5,
            'bundler_max': 18,
            'top10_min': 15,
        },
        'tier_c': {
            'mcap_max': 15000,
            'age_min': 2,
            'age_max': 6,
            'bundler_max': 18,
        },
        'aggressive': {
            'mcap_max': 15000,
            'bundler_max': 20,
        },
        'conservative': {
            'mcap_max': 8000,
            'age_min': 2,
            'age_max': 4,
            'bundler_max': 12,
            'holders_max': 300,
            'top10_min': 22,
        },
    }

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def get_all_entry_points(self) -> List[dict]:
        """Get all potential entry points with forward-looking ROI."""
        query = """
        WITH snapshots_with_future AS (
            SELECT
                t1.ca, t1.symbol, t1.ts as entry_ts,
                t1.mcap as entry_mcap,
                t1.holders, t1.age_days,
                t1.bundler_pct, t1.top10_holder_pct,
                t1.fresh_pct, t1.bot_degen_pct,
                (SELECT MAX(t2.mcap) FROM trending t2
                 WHERE t2.ca = t1.ca AND t2.ts > t1.ts) as max_future_mcap
            FROM trending t1
            WHERE t1.bluechip_pct IS NOT NULL AND t1.mcap > 0
        )
        SELECT *,
            CASE WHEN max_future_mcap IS NOT NULL AND entry_mcap > 0
                 THEN ROUND((max_future_mcap - entry_mcap) / entry_mcap * 100, 2)
                 ELSE NULL END as max_roi
        FROM snapshots_with_future
        WHERE max_future_mcap IS NOT NULL
        """
        cursor = self.conn.execute(query)
        return [dict(row) for row in cursor.fetchall()]

    def matches_formula(self, entry: dict, formula: dict) -> bool:
        """Check if entry matches formula criteria."""
        mcap = entry.get('entry_mcap', 0) or 0
        age = entry.get('age_days', 0) or 0
        bundler = entry.get('bundler_pct', 100) or 100
        holders = entry.get('holders', 0) or 0
        top10 = entry.get('top10_holder_pct', 0) or 0
        fresh = entry.get('fresh_pct', 100) or 100
        bot_degen = entry.get('bot_degen_pct', 100) or 100

        # Check each criterion if defined
        if 'mcap_max' in formula and mcap >= formula['mcap_max']:
            return False
        if 'mcap_min' in formula and mcap < formula['mcap_min']:
            return False
        if 'age_min' in formula and age < formula['age_min']:
            return False
        if 'age_max' in formula and age > formula['age_max']:
            return False
        if 'bundler_max' in formula and bundler >= formula['bundler_max']:
            return False
        if 'bundler_min' in formula and bundler < formula['bundler_min']:
            return False
        if 'holders_max' in formula and holders >= formula['holders_max']:
            return False
        if 'holders_min' in formula and holders < formula['holders_min']:
            return False
        if 'top10_min' in formula and top10 < formula['top10_min']:
            return False
        if 'top10_max' in formula and top10 > formula['top10_max']:
            return False
        if 'fresh_max' in formula and fresh >= formula['fresh_max']:
            return False
        if 'bot_degen_max' in formula and bot_degen >= formula['bot_degen_max']:
            return False

        return True

    def backtest_formula(self, formula: dict, name: str, entries: List[dict]) -> BacktestResult:
        """Backtest a single formula."""
        matching_entries = [e for e in entries if self.matches_formula(e, formula)]

        if not matching_entries:
            return BacktestResult(
                name=name,
                total_signals=0,
                winners=0,
                win_rate=0.0,
                avg_roi=0.0,
                best_roi=0.0,
                worst_roi=0.0
            )

        rois = [e['max_roi'] for e in matching_entries if e['max_roi'] is not None]
        winners = len([r for r in rois if r > 100])

        return BacktestResult(
            name=name,
            total_signals=len(matching_entries),
            winners=winners,
            win_rate=round(winners / len(matching_entries) * 100, 1) if matching_entries else 0,
            avg_roi=round(sum(rois) / len(rois), 1) if rois else 0,
            best_roi=max(rois) if rois else 0,
            worst_roi=min(rois) if rois else 0
        )

    def run_all_backtests(self) -> List[BacktestResult]:
        """Run backtests for all predefined formulas."""
        entries = self.get_all_entry_points()
        results = []

        for name, formula in self.FORMULAS.items():
            result = self.backtest_formula(formula, name, entries)
            results.append(result)

        return sorted(results, key=lambda x: x.win_rate, reverse=True)

    def show_matching_tokens(self, formula_name: str):
        """Show tokens matching a specific formula."""
        if formula_name not in self.FORMULAS:
            print(f"Unknown formula: {formula_name}")
            return

        formula = self.FORMULAS[formula_name]
        entries = self.get_all_entry_points()
        matching = [e for e in entries if self.matches_formula(e, formula)]

        print(f"\nTokens matching '{formula_name}' formula:")
        print("-" * 80)

        for e in sorted(matching, key=lambda x: x['max_roi'] or 0, reverse=True):
            result = 'WIN' if (e['max_roi'] or 0) > 100 else 'LOSS'
            print(f"{e['symbol']:12} | mcap: ${e['entry_mcap']:>8,.0f} | "
                  f"ROI: {e['max_roi']:>8.1f}% | {result}")

        print("-" * 80)
        print(f"Total: {len(matching)} entries")

    def close(self):
        self.conn.close()


def main():
    parser = argparse.ArgumentParser(description='Backtest ROI prediction formulas')
    parser.add_argument('--db', required=True, help='Path to trending.db')
    parser.add_argument('--show-tokens', help='Show tokens for specific formula')
    args = parser.parse_args()

    backtester = FormulaBacktester(args.db)

    try:
        if args.show_tokens:
            backtester.show_matching_tokens(args.show_tokens)
        else:
            results = backtester.run_all_backtests()

            print("\n" + "="*70)
            print("BACKTEST RESULTS")
            print("="*70)
            print(f"{'Formula':<15} {'Signals':>8} {'Winners':>8} {'Win Rate':>10} {'Avg ROI':>10}")
            print("-"*70)

            for r in results:
                print(f"{r.name:<15} {r.total_signals:>8} {r.winners:>8} "
                      f"{r.win_rate:>9.1f}% {r.avg_roi:>9.1f}%")

            print("-"*70)
            print("\nFormula Details:")
            for name, formula in FormulaBacktester.FORMULAS.items():
                print(f"\n  {name}:")
                for k, v in formula.items():
                    print(f"    {k}: {v}")

    finally:
        backtester.close()


if __name__ == '__main__':
    main()
