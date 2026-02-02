#!/usr/bin/env python3
"""
Token ROI Scorer
Score tokens based on the optimized formula for predicting ROI.
"""

import sqlite3
import argparse
from datetime import datetime
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class TokenScore:
    """Token scoring result."""
    ca: str
    symbol: str
    mcap: float
    holders: int
    age_days: float
    bundler_pct: float
    top10_pct: float
    score: int
    grade: str
    signals: List[str]


class TokenScorer:
    """Score tokens based on ROI prediction formula."""

    # Best formula thresholds (66.7% win rate)
    THRESHOLDS = {
        'mcap_max': 10000,
        'age_min': 2,
        'age_max': 5,
        'bundler_max': 18,
        'holders_max': 350,
        'top10_min': 20,
    }

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def get_latest_snapshot(self) -> List[dict]:
        """Get the latest snapshot of all tokens."""
        query = """
        SELECT t1.*
        FROM trending t1
        INNER JOIN (
            SELECT ca, MAX(ts) as max_ts
            FROM trending
            GROUP BY ca
        ) t2 ON t1.ca = t2.ca AND t1.ts = t2.max_ts
        WHERE t1.bluechip_pct IS NOT NULL
        """
        cursor = self.conn.execute(query)
        return [dict(row) for row in cursor.fetchall()]

    def score_token(self, token: dict) -> TokenScore:
        """Score a single token based on the formula."""
        signals = []
        score = 0

        mcap = token.get('mcap', 0) or 0
        age_days = token.get('age_days', 0) or 0
        bundler_pct = token.get('bundler_pct', 100) or 100
        holders = token.get('holders', 0) or 0
        top10_pct = token.get('top10_holder_pct', 0) or 0

        # Score mcap (max 25 points)
        if mcap < 8000:
            score += 25
            signals.append(f"mcap ${mcap:.0f} < $8k (excellent)")
        elif mcap < self.THRESHOLDS['mcap_max']:
            score += 20
            signals.append(f"mcap ${mcap:.0f} < $10k (good)")
        elif mcap < 15000:
            score += 10
            signals.append(f"mcap ${mcap:.0f} < $15k (ok)")

        # Score age (max 20 points)
        if self.THRESHOLDS['age_min'] <= age_days <= self.THRESHOLDS['age_max']:
            score += 20
            signals.append(f"age {age_days:.1f}d in sweet spot (2-5d)")
        elif age_days < 7:
            score += 10
            signals.append(f"age {age_days:.1f}d acceptable")

        # Score bundler (max 20 points)
        if bundler_pct < 10:
            score += 20
            signals.append(f"bundler {bundler_pct:.1f}% very low (excellent)")
        elif bundler_pct < self.THRESHOLDS['bundler_max']:
            score += 15
            signals.append(f"bundler {bundler_pct:.1f}% < 18% (good)")
        elif bundler_pct < 25:
            score += 5
            signals.append(f"bundler {bundler_pct:.1f}% moderate")
        else:
            signals.append(f"bundler {bundler_pct:.1f}% HIGH (red flag)")

        # Score holders (max 15 points)
        if 100 <= holders <= 250:
            score += 15
            signals.append(f"holders {holders} in sweet spot (100-250)")
        elif holders < self.THRESHOLDS['holders_max']:
            score += 10
            signals.append(f"holders {holders} < 350 (good)")
        else:
            signals.append(f"holders {holders} too many (crowded)")

        # Score top10 (max 20 points)
        if top10_pct >= self.THRESHOLDS['top10_min']:
            score += 20
            signals.append(f"top10 {top10_pct:.1f}% > 20% (committed holders)")
        elif top10_pct >= 15:
            score += 10
            signals.append(f"top10 {top10_pct:.1f}% moderate")
        else:
            signals.append(f"top10 {top10_pct:.1f}% too low")

        # Determine grade
        if score >= 80:
            grade = 'S'
        elif score >= 65:
            grade = 'A'
        elif score >= 50:
            grade = 'B'
        elif score >= 35:
            grade = 'C'
        else:
            grade = 'D'

        return TokenScore(
            ca=token.get('ca', ''),
            symbol=token.get('symbol', 'UNKNOWN'),
            mcap=mcap,
            holders=holders,
            age_days=age_days,
            bundler_pct=bundler_pct,
            top10_pct=top10_pct,
            score=score,
            grade=grade,
            signals=signals
        )

    def matches_best_formula(self, token: dict) -> bool:
        """Check if token matches the best formula (66.7% win rate)."""
        mcap = token.get('mcap', 0) or 0
        age_days = token.get('age_days', 0) or 0
        bundler_pct = token.get('bundler_pct', 100) or 100
        holders = token.get('holders', 0) or 0
        top10_pct = token.get('top10_holder_pct', 0) or 0

        return (
            mcap < self.THRESHOLDS['mcap_max'] and
            self.THRESHOLDS['age_min'] <= age_days <= self.THRESHOLDS['age_max'] and
            bundler_pct < self.THRESHOLDS['bundler_max'] and
            holders < self.THRESHOLDS['holders_max'] and
            top10_pct > self.THRESHOLDS['top10_min']
        )

    def score_all(self, min_grade: str = 'C') -> List[TokenScore]:
        """Score all tokens and filter by minimum grade."""
        grade_order = {'S': 5, 'A': 4, 'B': 3, 'C': 2, 'D': 1}
        min_grade_value = grade_order.get(min_grade, 2)

        tokens = self.get_latest_snapshot()
        results = []

        for token in tokens:
            score_result = self.score_token(token)
            if grade_order.get(score_result.grade, 0) >= min_grade_value:
                results.append(score_result)

        return sorted(results, key=lambda x: x.score, reverse=True)

    def find_signals(self) -> List[TokenScore]:
        """Find tokens matching the best formula."""
        tokens = self.get_latest_snapshot()
        signals = []

        for token in tokens:
            if self.matches_best_formula(token):
                score_result = self.score_token(token)
                signals.append(score_result)

        return sorted(signals, key=lambda x: x.score, reverse=True)

    def close(self):
        self.conn.close()


def main():
    parser = argparse.ArgumentParser(description='Score tokens for ROI prediction')
    parser.add_argument('--db', required=True, help='Path to trending.db')
    parser.add_argument('--min-grade', default='C', choices=['S', 'A', 'B', 'C', 'D'],
                        help='Minimum grade to show')
    parser.add_argument('--signals-only', action='store_true',
                        help='Only show tokens matching best formula')
    args = parser.parse_args()

    scorer = TokenScorer(args.db)

    try:
        if args.signals_only:
            results = scorer.find_signals()
            print(f"\n{'='*60}")
            print("SIGNALS (Best Formula - 66.7% Win Rate)")
            print(f"{'='*60}")
        else:
            results = scorer.score_all(args.min_grade)
            print(f"\n{'='*60}")
            print(f"TOKEN SCORES (Grade >= {args.min_grade})")
            print(f"{'='*60}")

        if not results:
            print("\nNo tokens match the criteria.")
            return

        for r in results:
            print(f"\n[{r.grade}] {r.symbol} (Score: {r.score})")
            print(f"    CA: {r.ca}")
            print(f"    Mcap: ${r.mcap:,.0f} | Holders: {r.holders} | Age: {r.age_days:.1f}d")
            print(f"    Bundler: {r.bundler_pct:.1f}% | Top10: {r.top10_pct:.1f}%")
            print(f"    Signals:")
            for signal in r.signals:
                print(f"      - {signal}")

        print(f"\n{'='*60}")
        print(f"Total: {len(results)} tokens")

    finally:
        scorer.close()


if __name__ == '__main__':
    main()
