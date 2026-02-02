#!/usr/bin/env python3
"""
Token Alert Monitor
Monitor database for new tokens matching the best formula.
"""

import sqlite3
import argparse
import time
import json
from datetime import datetime
from typing import Set, List, Optional
import os

# Optional: Telegram notification
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False


class AlertMonitor:
    """Monitor for new token signals."""

    # Best formula thresholds (66.7% win rate)
    THRESHOLDS = {
        'mcap_max': 10000,
        'age_min': 2,
        'age_max': 5,
        'bundler_max': 18,
        'holders_max': 350,
        'top10_min': 20,
    }

    def __init__(self, db_path: str, telegram_token: str = None, telegram_chat_id: str = None):
        self.db_path = db_path
        self.telegram_token = telegram_token
        self.telegram_chat_id = telegram_chat_id
        self.alerted_tokens: Set[str] = set()
        self.load_alerted_tokens()

    def load_alerted_tokens(self):
        """Load previously alerted tokens from file."""
        cache_file = os.path.expanduser('~/.token_alerts_cache.json')
        if os.path.exists(cache_file):
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    self.alerted_tokens = set(data.get('alerted', []))
            except:
                pass

    def save_alerted_tokens(self):
        """Save alerted tokens to file."""
        cache_file = os.path.expanduser('~/.token_alerts_cache.json')
        try:
            with open(cache_file, 'w') as f:
                json.dump({'alerted': list(self.alerted_tokens)}, f)
        except:
            pass

    def get_matching_tokens(self) -> List[dict]:
        """Get tokens matching the best formula."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row

        query = """
        SELECT t1.*,
               datetime(t1.ts, 'unixepoch', '+7 hours') as local_time
        FROM trending t1
        INNER JOIN (
            SELECT ca, MAX(ts) as max_ts
            FROM trending
            GROUP BY ca
        ) t2 ON t1.ca = t2.ca AND t1.ts = t2.max_ts
        WHERE t1.bluechip_pct IS NOT NULL
          AND t1.mcap < ?
          AND t1.age_days BETWEEN ? AND ?
          AND t1.bundler_pct < ?
          AND t1.holders < ?
          AND t1.top10_holder_pct > ?
        """

        cursor = conn.execute(query, (
            self.THRESHOLDS['mcap_max'],
            self.THRESHOLDS['age_min'],
            self.THRESHOLDS['age_max'],
            self.THRESHOLDS['bundler_max'],
            self.THRESHOLDS['holders_max'],
            self.THRESHOLDS['top10_min'],
        ))

        results = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return results

    def format_alert(self, token: dict) -> str:
        """Format token alert message."""
        symbol = token.get('symbol', 'UNKNOWN')
        ca = token.get('ca', '')
        mcap = token.get('mcap', 0)
        holders = token.get('holders', 0)
        age_days = token.get('age_days', 0)
        bundler = token.get('bundler_pct', 0)
        top10 = token.get('top10_holder_pct', 0)
        local_time = token.get('local_time', '')

        msg = f"""
NEW SIGNAL: {symbol}

CA: {ca}

Metrics:
  Mcap: ${mcap:,.0f}
  Holders: {holders}
  Age: {age_days:.1f} days
  Bundler: {bundler:.1f}%
  Top10: {top10:.1f}%

Formula: 66.7% Win Rate
Time: {local_time}

Links:
  DexScreener: https://dexscreener.com/solana/{ca}
  Birdeye: https://birdeye.so/token/{ca}
  Jupiter: https://jup.ag/swap/SOL-{ca}
"""
        return msg.strip()

    def send_telegram(self, message: str):
        """Send Telegram notification."""
        if not HAS_REQUESTS or not self.telegram_token or not self.telegram_chat_id:
            return

        url = f"https://api.telegram.org/bot{self.telegram_token}/sendMessage"
        payload = {
            'chat_id': self.telegram_chat_id,
            'text': message,
            'parse_mode': 'HTML'
        }

        try:
            requests.post(url, json=payload, timeout=10)
        except Exception as e:
            print(f"Telegram error: {e}")

    def check_and_alert(self) -> List[dict]:
        """Check for new signals and send alerts."""
        tokens = self.get_matching_tokens()
        new_signals = []

        for token in tokens:
            ca = token.get('ca', '')
            if ca and ca not in self.alerted_tokens:
                self.alerted_tokens.add(ca)
                new_signals.append(token)

                # Print to console
                alert_msg = self.format_alert(token)
                print("\n" + "="*60)
                print(alert_msg)
                print("="*60)

                # Send Telegram notification
                self.send_telegram(alert_msg)

        if new_signals:
            self.save_alerted_tokens()

        return new_signals

    def run_loop(self, interval: int = 300):
        """Run monitoring loop."""
        print(f"Starting alert monitor...")
        print(f"Database: {self.db_path}")
        print(f"Check interval: {interval} seconds")
        print(f"Formula: mcap<$10k, age 2-5d, bundler<18%, holders<350, top10>20%")
        print(f"Expected win rate: 66.7%")
        print("\nWaiting for signals...\n")

        while True:
            try:
                new_signals = self.check_and_alert()
                if new_signals:
                    print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Found {len(new_signals)} new signal(s)")
                else:
                    print(f"[{datetime.now().strftime('%H:%M:%S')}] No new signals", end='\r')

                time.sleep(interval)

            except KeyboardInterrupt:
                print("\n\nStopping monitor...")
                break
            except Exception as e:
                print(f"\nError: {e}")
                time.sleep(60)


def main():
    parser = argparse.ArgumentParser(description='Monitor for token signals')
    parser.add_argument('--db', required=True, help='Path to trending.db')
    parser.add_argument('--interval', type=int, default=300,
                        help='Check interval in seconds (default: 300)')
    parser.add_argument('--telegram-token', help='Telegram bot token')
    parser.add_argument('--telegram-chat-id', help='Telegram chat ID')
    parser.add_argument('--once', action='store_true', help='Check once and exit')
    args = parser.parse_args()

    monitor = AlertMonitor(
        db_path=args.db,
        telegram_token=args.telegram_token,
        telegram_chat_id=args.telegram_chat_id
    )

    if args.once:
        signals = monitor.check_and_alert()
        print(f"\nFound {len(signals)} signal(s)")
    else:
        monitor.run_loop(args.interval)


if __name__ == '__main__':
    main()
