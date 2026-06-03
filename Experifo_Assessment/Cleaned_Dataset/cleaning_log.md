# Data Cleaning Log

**Step 1: Raw Data Ingested**
- Loaded raw restaurant dataset containing **39** entries.

**Step 2: Duplicate Detection**
- Checked for duplicates using a combination of name and locality.
  - Found duplicate record: `Durga Café` in `College Road` (Row Index: 4)
  - Found duplicate record: `Durga Café` in `College Road` (Row Index: 35)
- Action: Dropped exact name + locality duplicates. Removed **1** direct duplicates. Record count is now **38**.
- Fuzzy Duplicate Detected:
  - Entry 1: `Viju's Dabeli & Sandwich` (Rating: 4.4)
  - Entry 2: `Viju's Dabeli and Sandwich` (Rating: 4.4 star)
  - Action: Removed the fuzzy duplicate `Viju's Dabeli and Sandwich`. Standardized all references to `Viju's Dabeli & Sandwich`.
- Final unique restaurant count after duplicate removal: **37**.

**Step 3: Missing Value and Type Conversions**
- Calculated median rating for valid outlets: **4.1**.
  - Imputing missing/NEW rating for `Sippers Choice Cafe` with median rating `4.1`.
  - Imputing missing/NEW rating for `Belgian Waffle Station` with median rating `4.1`.
- Calculated median Cost for Two: **₹400**.
- Standardized delivery times to integer minutes. Imputed missing values with median delivery time (**25 mins**).
- Standardized Restaurant Type. Mapped 'Unknown' or missing values to 'Dine-In' (majority class).

**Step 4: Cuisine Normalization**
- Standardized spelling: replaced all occurrences of typo `Chineese` with `Chinese`.
- Normalized comma spacings in multi-cuisine listings (e.g. `North Indian, South Indian`).
