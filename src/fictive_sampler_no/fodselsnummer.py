import datetime
import random

WEIGHTS_K1 = (3, 7, 6, 1, 8, 9, 4, 5, 2)
WEIGHTS_K2 = (5, 4, 3, 2, 7, 6, 5, 4, 3, 2)


def _control_digit(digits: tuple[int, ...], weights: tuple[int, ...]) -> int | None:
    total = sum(d * w for d, w in zip(digits, weights))
    rest = total % 11
    if rest == 0:
        return 0
    k = 11 - rest
    return None if k == 10 else k


def _individnummer_range(year: int) -> list[int]:
    if 1854 <= year <= 1899:
        return list(range(500, 750))
    if 1900 <= year <= 1999:
        base = list(range(0, 500))
        if 1940 <= year <= 1999:
            base += list(range(900, 1000))
        return base
    if 2000 <= year <= 2039:
        return list(range(500, 1000))
    raise ValueError(f"year {year} is outside supported fødselsnummer ranges (1854–2039)")


def invalid_fodselsnummer(day: int, month: int, year: int, gender: str) -> str:
    """Generate an 11-digit Norwegian fødselsnummer with a real birth date,
    plausible individnummer for the year, correct gender parity (even=F,
    odd=M), and deliberately wrong kontrollsiffer (MOD-11 check fails).

    gender: 'M' / 'F' (case-insensitive).
    """
    datetime.date(year, month, day)  # validates calendar date

    g = gender.strip().upper()
    if g not in ("M", "F"):
        raise ValueError("gender must be 'M' or 'F'")
    want_even = g == "F"

    date_digits = tuple(int(c) for c in f"{day:02d}{month:02d}{year % 100:02d}")

    candidates = _individnummer_range(year)
    random.shuffle(candidates)
    for indiv in candidates:
        last = indiv % 10
        if (last % 2 == 0) != want_even:
            continue
        indiv_digits = tuple(int(c) for c in f"{indiv:03d}")
        first_nine = date_digits + indiv_digits
        k1 = _control_digit(first_nine, WEIGHTS_K1)
        if k1 is None:
            continue
        k2 = _control_digit(first_nine + (k1,), WEIGHTS_K2)
        if k2 is None:
            continue

        bad_k1 = (k1 + 1) % 10
        bad_k2 = (k2 + 1) % 10
        return "".join(str(d) for d in first_nine) + f"{bad_k1}{bad_k2}"

    raise RuntimeError(f"no valid individnummer found for {year}-{month:02d}-{day:02d} {g}")
