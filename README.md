A Legal Entity Identifier (LEI) is a 20-character code that identifies a company, fund or other legal entity in financial transactions, so that regulators can see who is trading with whom. This dataset has all 3.5 million LEIs in GLEIF's Golden Copy, current and past: with legal name, country, city, legal form, entity status, registration status and dates, and the entity's number in its business register, from the Global Legal Entity Identifier Foundation's (GLEIF) Golden Copy of 12 December 2026.

## What stands out

- **Only 2 million of the 3.5 million LEIs are current.** 1.2 million have lapsed because their annual renewal was not completed, and 260,000 are retired because the entity closed or merged.
- **Registrations jumped in 2017**, to half a million, ahead of the EU's MiFID II rules: from 3 January 2018, EU investment firms needed an LEI for any company or fund client whose trades they report ("no LEI, no trade"). About half of those are no longer current.
- **India now has the most LEIs** (420,000), ahead of the United States (370,000), Italy (270,000), Germany (260,000) and the UK (240,000). More than half of US LEIs (210,000) have lapsed.
- **In China only 2,500 of 107,000 LEIs are current**; almost all the rest have lapsed.

## Data

- `data/lei-records-01.csv` to `data/lei-records-04.csv`, then `data/lei-05.csv` to `data/lei-32.csv` (some split in two, such as `lei-26a.csv` and `lei-26b.csv`): one row per LEI (3,526,471), sorted by LEI and split into files of 20 MB or less; `data/partitions.csv` says which LEIs each file holds.
- `data/registrations-by-year.csv`: LEIs first issued each year since 2012, and how many are still current.
- `data/leis-by-country.csv`: LEIs by country of legal address and status.

The full Golden Copy has more than 300 columns (other names, transliterations, headquarters address, legal entity events, successor entities); this dataset keeps 16 selected columns. Parent and child relationships (GLEIF's Level 2 data) are not included.

## Caveats

- **Lapsed does not mean closed.** A lapsed LEI is one whose annual renewal was not completed by its due date; the entity usually still exists. `entity_status` says whether the entity itself is active.
- **Not every company has an LEI.** Most entities register because a regulation requires it (for trading, reporting or borrowing), so counts by country reflect regulation, not the size of the economy.
- **`initial_registration_date` is when the LEI was issued**, not when the company was founded (that is `entity_creation_date`, where reported).
- **One day's snapshot.** GLEIF publishes a new Golden Copy three times a day.

## Source and licence

[Global Legal Entity Identifier Foundation (GLEIF)](https://www.gleif.org/), [Golden Copy](https://www.gleif.org/en/lei-data/gleif-golden-copy/download-the-golden-copy), Level 1 LEI-CDF 3.1 CSV, publish of 12 December 2026 16:00 UTC (3,526,471 records), downloaded on 12 December 2026. The source ZIP (about 490 MB) is not stored here; `archive/` holds its manifest, HTTP headers and SHA-256.

Licence: [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). GLEIF's [LEI Data Terms of Use](https://www.gleif.org/en/meta/lei-data-terms-of-use): "The data available through the Access Service are provided under the CC0 licence". No attribution is required; source: GLEIF. GLEIF does not endorse this dataset, and the CC0 grant does not cover GLEIF's name or marks.

Changes made here: 16 of the Golden Copy's columns kept and renamed, dates cut to the day, records sorted by LEI and split into files, and the two summary tables computed.

## Upkeep

Frozen snapshot of the Golden Copy of 12 December 2026. `scripts/build.py` rebuilds every file from that ZIP (URL in `archive/manifest.json`).
