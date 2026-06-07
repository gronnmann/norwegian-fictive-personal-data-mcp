# fictive-sampler-no

An MCP (Model Context Protocol) server that hands an LLM **plausible-looking but verifiably fake** Norwegian identifiers — phone numbers, fødselsnumre (SSN), and license plates — for use when writing Norway-set fiction (murder mysteries, scripts, exercises) without the risk of accidentally naming a real person, line, or vehicle.

All three outputs are constructed from official Norwegian numbering rules and then made provably non-real, either by drawing from a reserved range, by deliberately breaking a checksum, or by avoiding the issued prefix set.

---

## Quick install

You need [`uv`](https://docs.astral.sh/uv/) installed (`brew install uv` on macOS). Then the server can be installed and run **without cloning** — `uvx` fetches it straight from GitHub:

### Claude Code
```bash
claude mcp add fictive-sampler-no -- \
  uvx --from git+https://github.com/gronnmann/norwegian-fictive-personal-data-mcp.git fictive-sampler-no
```

Add `-s user` to install globally for every project, or `-s project` (run from inside a project directory) to write to that project's `.mcp.json`.

### Claude Desktop
Add to `~/Library/Application Support/Claude/claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "fictive-sampler-no": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/gronnmann/norwegian-fictive-personal-data-mcp.git",
        "fictive-sampler-no"
      ]
    }
  }
}
```

### Any other MCP client
Run `uvx --from git+https://github.com/gronnmann/norwegian-fictive-personal-data-mcp.git fictive-sampler-no` as a stdio command.

`uvx` caches the build, so subsequent launches are fast. To pull the latest code, `uv cache clean` or pass `--refresh`.

---

## Tools

| Tool | Signature | Example output |
| --- | --- | --- |
| `fictive_phone_number` | `() -> str` | `6805 1257` |
| `invalid_fodselsnummer_for` | `(day: int, month: int, year: int, gender: "M" \| "F") -> str` | `22067631290` |
| `fictive_license_plate` | `() -> str` | `OH 99675` |

---

## How the data is selected

### Phone numbers

Sampled uniformly from **Nkom's reserved TV/film range**:

> **Nummerserie for TV- og filmproduksjon**
> Fra `68 05 00 00` – Til `68 05 99 99` — 10 000 numbers — Status: **BLOKKERT** — Category: TV- og filmproduksjon.

Nkom (the Norwegian Communications Authority) sets aside this block specifically so productions can show numbers on screen without ringing a real subscriber. The block is BLOKKERT in the national numbering plan, meaning no telecom operator is allowed to assign these numbers. We pick a random suffix in `0000`–`9999` and format as `6805 XXXX`.

Source: Nkom's number plan (`nkom.no` → Nummerserier → TV- og filmproduksjon).

### Fødselsnummer (Norwegian SSN)

A fødselsnummer is 11 digits laid out as:

```
D D M M Y Y  I I I  K1 K2
└── date ──┘ └indiv┘ └ctl┘
```

- **Digits 1–6 — birth date** as `DDMMYY` (using the last two digits of the year).
- **Digits 7–9 — individnummer**, a serial within the day. The third digit (= digit 9 of the fnr) encodes **gender**: even = female, odd = male.
- **Digits 10–11 — kontrollsiffer**, two MOD-11 check digits.

The individnummer range depends on the birth year, so a real-looking fnr has to use the right window:

| Birth years | Allowed individnummer |
| --- | --- |
| 1854 – 1899 | 500 – 749 |
| 1900 – 1999 | 000 – 499 |
| 1940 – 1999 | 000 – 499 **plus** 900 – 999 (overflow) |
| 2000 – 2039 | 500 – 999 |

The **kontrollsiffer** are computed by MOD-11 with two weight vectors:

```
weights for k1: 3, 7, 6, 1, 8, 9, 4, 5, 2
weights for k2: 5, 4, 3, 2, 7, 6, 5, 4, 3, 2

k1 = (11 − (Σ wᵢ · dᵢ mod 11)) mod 11    over d1..d9
k2 = (11 − (Σ wᵢ · dᵢ mod 11)) mod 11    over d1..d9, k1
```

If either computed digit is 10, the whole fnr is invalid by construction (Skatteetaten "forkaster" that individnummer) — the generator silently retries with a different individnummer in those cases.

**Why this generator produces invalid numbers — on purpose:**
We compute the *correct* `k1`, `k2` for the chosen date + individnummer, then emit `(k1 + 1) mod 10`, `(k2 + 1) mod 10`. Both control digits are off by one, so MOD-11 fails on at least one of them — the result cannot be a valid fødselsnummer. Everything *before* the control digits is internally consistent (real date, correct individnummer range, correct gender parity), so the number still passes a casual eyeball check in a script or a courtroom scene.

Sources: skatteetaten.no ("Fødselsnummer"), fnrinfo.no ("Beregning av kontrollsiffer").

### License plates

A standard Norwegian car/truck plate is `LL NNNNN` — two letters followed by a 5-digit number in 10000–99999. The two-letter prefix is assigned by **Statens vegvesen** to specific trafikkstasjoner (e.g. `DA`–`DZ` for Oslo, `BL`–`CB` for Asker/Bærum, `SN`–`SZ` and onward for Bergen), plus a few national groups (`EL`/`EK`/`EV`/... for electric, `GA` for gas, `HY` for hydrogen, `CD` for diplomatic).

There are 26 × 26 = **676** possible two-letter prefixes. The current Statens vegvesen issued set covers **414** of them. We hard-code that issued set and sample uniformly from the **262 unassigned combinations** (most of `I*`, `O*`, `Q*`, plus scattered combinations like `AG`, `AM`, `AO`, `BG`, `BI`, …). The 5-digit suffix is then a uniform draw from 10000–99999.

Because the prefix has never been issued to any trafikkstasjon, the plate can't match a real vehicle registration — but it still reads like a normal Norwegian plate.

Source: vegvesen.no ("Skiltserier").

---

## Safety guarantees

| Output | Why it cannot collide with reality |
| --- | --- |
| Phone | Inside Nkom's BLOKKERT TV/film range — no operator may assign it. |
| Fødselsnummer | Final two digits are deliberately wrong; the standard MOD-11 validation rejects it. |
| License plate | Two-letter prefix is not in the Statens vegvesen issued list, so no vehicle could carry it. |

---

## Local development

```bash
git clone git@github.com:gronnmann/norwegian-fictive-personal-data-mcp.git
cd norwegian-fictive-personal-data-mcp
uv venv && source .venv/bin/activate
uv pip install -e .

# Inspect with the MCP dev UI:
uv run mcp dev src/fictive_sampler_no/server.py
```

Project layout:

```
src/fictive_sampler_no/
├── __main__.py          # entry point (runs FastMCP over stdio)
├── server.py            # FastMCP instance + @mcp.tool() declarations
├── phone.py             # Nkom TV/film range sampler
├── fodselsnummer.py     # MOD-11 helpers + invalid-fnr generator
└── license_plate.py     # ASSIGNED prefix set + complement sampler
```

The console script is `fictive-sampler-no` (defined in `pyproject.toml`). This name — not the GitHub repo name — is what you pass after `uvx --from …` and what appears as the MCP server command.

---

## Sources

- Nkom — Nummerserie for TV- og filmproduksjon: <https://nkom.no/telefoni-og-telefonnummer/nummerserier-for-telefoni>
- Skatteetaten — Fødselsnummer: <https://www.skatteetaten.no/person/folkeregister/fodsel-og-navnevalg/barn-fodt-i-norge/fodselsnummer/>
- fnrinfo — Beregning av kontrollsiffer: <https://www.fnrinfo.no/Teknisk/BeregneKontrollsifre.aspx>
- Statens vegvesen — Skiltserier: <https://www.vegvesen.no/kjoretoy/eie-og-vedlikeholde/skilt/skiltserier/>

---

## License

MIT — see [LICENSE](LICENSE).
