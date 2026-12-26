China is the leading producer of 20 of the 38 critical-mineral commodities for which the US Geological Survey gives a world total and country figures in 2025, and of 35 of 72 commodities overall. It mines 69% of the world's rare earths and 78% of its natural graphite, and produces nearly all of its primary gallium. This dataset gives mine and refinery production, production capacity and reserves by country for about 90 mineral commodities in 2024 and 2025, from the USGS Mineral Commodity Summaries 2026.

## What stands out

- **Some minerals come almost entirely from one country**: Brazil mines 93% of the world's niobium and Congo (Kinshasa) 74% of its cobalt.
- **Lithium is more spread out**: Australia mined 92,000 tonnes in 2025, 32% of the world's 290,000 tonnes, ahead of China (62,000) and Chile (56,000).
- **Where minerals are mined and where they are processed can differ**: Chile mines the most copper (23% of the world's mine output), while China refines the most (48% of refined copper).

## Data

- `data/mineral-statistics.csv`: one row per mineral, country, measure and year (2024 and 2025): production, capacity or reserves as USGS reports them, with the unit, what exactly is measured, whether the mineral is on the 2025 US critical minerals list, and USGS's notes. Where USGS gives a code or word instead of a number (W for withheld company data, NA, a range or "Large"), it is kept as text and the number is left blank.
- `data/leading-producers.csv`: for each mineral and measure with a numeric world total in 2025, the leading producing country and its share of world production. USGS reports some minerals in several forms (bauxite, alumina and aluminium; titanium concentrates and sponge metal), so commodities are counted as USGS lists them. Neon, krypton and xenon are left out: USGS names only the United States and puts the rest of the world, most of the output, under "Other countries".

The 2025 figures are USGS estimates made early in 2026. World totals are rounded, so shares are approximate. Where a country's output is withheld (often the United States, marked W), USGS leaves it out of the world total, so that country cannot be ranked and shares are of the reported total. The United States' own production, trade and prices are in [us-mineral-statistics](https://datahub.io/core/us-mineral-statistics).

## Source and licence

U.S. Geological Survey, National Minerals Information Center, [Mineral Commodity Summaries 2026 Data Release](https://www.sciencebase.gov/catalog/item/69837e43b66b01367d7ec7c7), published 6 February 2026, doi:10.5066/P1WKQ63T. USGS-authored data are in the public domain as works of the US federal government; USGS asks to be credited.

## Upkeep

Frozen snapshot of the 2026 edition, retrieved 19 December 2026. USGS publishes a new edition each January or February. To rebuild, run `python3 scripts/build.py` (standard library only), pointing `URL` at the new data release.
