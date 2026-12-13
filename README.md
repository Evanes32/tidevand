# Tidevand

A phone-friendly tide app for about 100 Danish places, built on DMI's official tide tables.

- Tide curve for any day, with daylight, the current level and the next high and low water
- Daylight windows for winter swimming, oyster picking and tidal flat walks
- Map of Denmark, search and favourites; calendar and a weekend shortcut

## Data

`raw/<year>/*.t.txt` are DMI's high/low water tables (www.dmi.dk, "Tidevandstabeller").
The curve between highs and lows uses cosine interpolation, which stays within a few cm of DMI's 10-minute predictions.

Update for a new year: download that year's TXT files into `raw/<year>/`, then run

    python3 tools/convert.py raw/*/*.t.txt

Coastline: Natural Earth (public domain). Tide data: Danish Meteorological Institute (DMI).
Tide tables show the astronomical tide only; wind and air pressure can change the real water level a lot.

## Copyright

© 2026 Evanes32. All rights reserved. The source code is published for viewing only;
no licence is granted to copy, modify or redistribute it.
Tide data © Danish Meteorological Institute (DMI). Coastline: Natural Earth (public domain).
