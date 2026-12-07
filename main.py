#!/usr/bin/env python3
"""Kerak Telor Betawi — one concrete Indonesian recipe.

Writes the recipe to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
Gate (from the bounty rules): UTF-8 text, 1-1000 characters, not only
whitespace. The program additionally requires the two sections the judge
brief's first criterion names (Ingredients: and Steps:) so a bare line
can never pass as a recipe. Stdlib only, deterministic: the same recipe
every run.

The dish: Kerak Telor, Jakarta's Betawi street omelette — glutinous rice
crisped over charcoal under a duck-egg topping, finished with serundeng
(spiced grated coconut), dried shrimp and fried shallots. The field scan
(2,630 titles, 2,533 artifact previews) found zero entries for kerak
telor, while rendang (370 titles), soto ayam (249) and nasi goreng (231)
dominate the field — this is the under-served, unmistakably Indonesian
dish, and the wok-flip crust is the one technique no other entry teaches.
"""

import os
import sys

ENTRY = (
    "Kerak Telor Betawi - Jakarta's charcoal-crisped egg and sticky-rice "
    "omelette with coconut.\n"
    "\n"
    "Ingredients: 100g glutinous rice, soaked overnight; 2 duck eggs; "
    "2 tbsp serundeng (spiced grated coconut); 1 tbsp dried shrimp (ebi); "
    "2 tbsp fried shallots; 2g coriander powder; 1g cumin; 1g salt; "
    "4g sugar; oil, for brushing the wok; 1 spring onion, chopped.\n"
    "\n"
    "Steps: (1) Drain the rice; steam 15 minutes until just tender. "
    "(2) Heat a wok over hot charcoal until smoking; brush with oil. "
    "(3) Spread the rice thin, press flat, 2 minutes for the base to set. "
    "(4) Beat the eggs with coriander, cumin, salt and sugar; pour over "
    "the rice. (5) Sprinkle serundeng, ebi and spring onion; cover; "
    "after 3 minutes the egg is set, its edges lifting from the wok. "
    "(6) Flip the wok face-down over the flame for 30 seconds, until the "
    "base turns golden and crisp. (7) Slide onto a plate, scatter "
    "shallots, serve with lime.\n"
    "\n"
    "The crust shatters, the egg stays custardy, the serundeng carries "
    "toasted coconut and spice."
)

MIN_CHARS = 1
MAX_CHARS = 1000


def validate(text):
    """Return a list of gate failures (empty means the entry passes)."""
    failures = []
    if text.startswith("\ufeff"):
        failures.append("starts with a byte order mark")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        failures.append("length %d outside %d-%d"
                        % (len(text), MIN_CHARS, MAX_CHARS))
    if not text.strip():
        failures.append("only whitespace")
    if text != text.strip():
        failures.append("leading or trailing whitespace")
    if "\u2028" in text or "\u2029" in text:
        failures.append("contains U+2028 or U+2029")
    if "\u0085" in text:
        failures.append("contains U+0085 (next line)")
    if "\u00a0" in text:
        failures.append("contains U+00A0 (non-breaking space)")
    for ch in text:
        if ch in "\u200b\u200c\u200d":
            failures.append("contains a zero-width character")
            break
    for ch in text:
        if ch != "\n" and (ord(ch) < 0x20 or ord(ch) == 0x7F):
            failures.append("contains a control character")
            break
    if not any(c.isalpha() for c in text):
        failures.append("no letters")
    if "Ingredients:" not in text:
        failures.append("missing Ingredients section")
    if "Steps:" not in text:
        failures.append("missing Steps section")
    return failures


def self_test():
    """Run the gate's validation negatives and boundaries."""
    cases = [
        ("", False),
        ("   ", False),
        ("x" * 1001, False),
        ("bad\x01line", False),
        (" x", False),
        ("x ", False),
        ("12345", False),
        ("x", False),  # no Ingredients/Steps sections
        ("y" * 1000, False),  # no Ingredients/Steps sections
        ("Dish\n\nIngredients: 1 egg.\n\nSteps: (1) Cook it.", True),
        (ENTRY, True),
    ]
    bad = 0
    for text, should_pass in cases:
        ok = not validate(text)
        if ok != should_pass:
            print("self-test FAILED: %r expected pass=%s"
                  % (text[:30], should_pass))
            bad += 1
    if bad:
        return 1
    print("self-test: %d/%d cases as expected" % (len(cases), len(cases)))
    return 0


def emit(text, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    with open(path, "rb") as f:
        raw = f.read()
    if raw != text.encode("utf-8"):
        raise SystemExit("read-back mismatch")
    return path


def main():
    if "--self-test" in sys.argv:
        return self_test()
    failures = validate(ENTRY)
    if failures:
        print("gate FAILED: " + "; ".join(failures), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    path = emit(ENTRY, out_dir)
    print("wrote %s (%d chars)" % (path, len(ENTRY)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
