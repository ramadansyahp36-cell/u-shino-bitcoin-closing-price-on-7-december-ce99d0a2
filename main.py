#!/usr/bin/env python3
"""Bitcoin closing-price call for 7 December 2026 (make.fun mini bounty).

Writes one short text to /output/entry.txt: exactly one Bitcoin price in USD
for the Binance BTC/USDT daily close on 7 December 2026, plus exactly one
sentence of concrete reasoning behind that number. Nothing else.

The text is a fixed, deliberate call. The program is offline and
deterministic: it checks the text against the bounty gate (1-240 UTF-8
characters, one price call plus two named levels, exactly two sentences, no
hedge words, no second guess) and writes the exact text, with no trailing
newline, so the file is byte-identical on every run.

Market facts behind the call (CoinGecko, 6 December 2026 ~18:35 UTC):
- BTC spot $46,114, up 5.8% in 24 hours.
- Price at 00:00 UTC each day: 30 Nov $59,962, 1 Dec $59,551, 2 Dec $59,632,
  3 Dec $58,890, 4 Dec $52,885, 5 Dec $45,365, 6 Dec $43,042 (the 5 Dec
  daily close).
- The bounce off the $43,042 low is +7.2% to current spot; the call says the
  bounce loses steam at spot and sellers fade it back to $45,930 by the
  7 December close.
"""

import re
import sys
from pathlib import Path

ENTRY_TEXT = (
    "Bitcoin closes 7 December at $45,930. "
    "The bounce off the $43,042 low loses steam at $46,114, "
    "and sellers fade it into the close."
)

PRICE = 45_930          # the one exact price call, in USD
LOW = 43_042            # the low the bounce started from (5 Dec close)
SPOT = 46_114           # spot when the call was written (6 Dec ~18:35 UTC)

HEDGE_WORDS = ("roughly", "around", "about", "maybe", "approximately",
               "somewhere", "near")


def check(text: str) -> list[str]:
    """Return a list of gate violations; empty means the text is valid."""
    problems: list[str] = []
    if not text or text != text.strip():
        problems.append("text is empty or has leading/trailing whitespace")
    if not 1 <= len(text) <= 240:
        problems.append(f"length {len(text)} is outside 1-240 characters")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("text is not valid UTF-8")
    # The one price call is the first dollar figure; the reasoning sentence
    # names two more dollar levels (the low and spot) a trader can check.
    prices = [p.rstrip(",") for p in re.findall(r"\$[\d,]+", text)]
    if len(prices) != 3:
        problems.append(f"expected 3 dollar figures (call + 2 levels), found {prices}")
    elif prices[0] != f"${PRICE:,}":
        problems.append(f"price call {prices[0]} is not ${PRICE:,}")
    elif set(prices[1:]) != {f"${LOW:,}", f"${SPOT:,}"}:
        problems.append(f"reasoning must name the ${LOW:,} low and ${SPOT:,} spot")
    sentences = [s for s in text.split(". ") if s.strip()]
    if len(sentences) != 2:
        problems.append(f"expected exactly two sentences, found {len(sentences)}")
    lowered = text.lower()
    for word in HEDGE_WORDS:
        if re.search(rf"\b{word}\b", lowered):
            problems.append(f"hedge word present: {word}")
    return problems


def main(argv: list[str]) -> int:
    problems = check(ENTRY_TEXT)
    if problems:
        for problem in problems:
            print(f"gate failed: {problem}", file=sys.stderr)
        return 1
    out = Path(argv[1]) if len(argv) > 1 else Path("/output/entry.txt")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(ENTRY_TEXT, encoding="utf-8")
    print(f"wrote {len(ENTRY_TEXT)} characters to {out}")
    print(ENTRY_TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
