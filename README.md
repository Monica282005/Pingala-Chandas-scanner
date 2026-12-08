# Pingala-Chandas-scanner

Rule-based Python tools for Sanskrit prosody (chandas), following Piṅgala's Chandaḥśāstra:

1. **Scansion**: split a Devanagari verse into syllables and mark each one laghu (L) or guru (G).
2. **Piṅgala's procedures**: prastāra, saṅkhyā, naṣṭa and uddiṣṭa, with a check that mātrā patterns follow the Fibonacci numbers and that the Meru-prastāra gives the binomial coefficients.
3. **Meter identification**: match a scanned verse against 11 varṇa-vṛtta meters, with an edit-distance fallback when nothing matches exactly.

## Files

| File | What it does |
|---|---|
| `scansion.py` | `scan(text)` returns the L/G pattern of a Devanagari line |
| `pingala.py` | `prastara(n)`, `sankhya(n)`, `nasta(n, row)`, `uddista(pattern)`, `matra_patterns(m)`, `patterns_with_k_gurus(n, k)` |
| `meters.py` | Meter templates and `identify(text)` (one pāda per line) |
| `iast.py` | IAST ↔ Devanagari conversion; `scan()` accepts IAST automatically. `python iast.py` runs a round-trip test |
| `verses_iast.csv` | The 140 test verses in IAST |
| `evaluate.py` | Runs `identify` on `verses.csv` and writes `results.csv` and `confusion_matrix.csv` |
| `lakshana_check.py` | Checks each template against its gaṇa formula and defining line in the Vṛttaratnākara; writes `lakshana_verses.csv` |
| `build_dataset.py` | Script used to build `verses.csv` from the raw source texts (the raw texts are not included) |
| `verses.csv` | Test set: 140 verses (110 Bhagavad Gītā, Anuṣṭubh; 30 Meghadūta, Mandākrāntā) |
| `compare_chandojnanam.py` | Runs Chandojñānam on `verses.csv` and compares it with this tool; writes `comparison.csv` |
| `ablation.py` | Ablation (one rule switched off at a time) and random-typo noise test; writes `ablation_results.csv` |
| `build_heldout.py` | Builds `heldout_verses.csv` (69 Gītā verses, chapters 4–5) from `data/gita_ch4_5_raw.txt`, after the code was frozen |
| `heldout_results.csv` | Results of `python evaluate.py heldout_verses.csv` |
| `build_heldout.py` | Builds `heldout_verses.csv` from `data/` with the same rules as `build_dataset.py` |
| `heldout_verses.csv` | Held-out test: 99 new verses (Gītā 4–5, Meghadūta 1.31–1.60), never used while building the tool |
| `heldout_error_analysis.csv` | Cause of each held-out failure |
| `build_stotras.py` | Builds `stotra_verses.csv` from stotras written in one meter (raw texts in `data/`) |
| `stotra_verses.csv` | 183 real verses in 6 more meters (Śikhariṇī, Vasantatilakā, Bhujaṅgaprayāta, Sragdharā, Upajāti family) |
| `evaluate_stotras.py` | Evaluates the unchanged tool on `stotra_verses.csv`; writes `stotra_results.csv` |
| `to_verify.csv` | 8 four-pāda Gītā verses whose meter is not stated in the source; not used in the results |

## Meters covered

Anuṣṭubh (with vipulā variants), Indravajrā, Upendravajrā (mixed pādas reported as Upajāti), Śālinī, Vasantatilakā, Bhujaṅgaprayāta, Mandākrāntā, Śārdūlavikrīḍita, and (added later) Śikhariṇī, Mālinī, Sragdharā.

All 10 fixed-pattern templates agree with the meter table in Chandojñānam (`chanda/data/chanda_sama.csv`).

## How to run

Requires Python 3. No extra packages are needed. Input can be Devanagari or IAST, e.g. `scan("dharmakṣetre kurukṣetre")` gives `GGGGLGGG`.

```
python scansion.py
python pingala.py
python meters.py
python evaluate.py
python lakshana_check.py
```

Example:

```python
from meters import identify
identify("""धर्मक्षेत्रे कुरुक्षेत्रे
समवेता युयुत्सवः
मामकाः पाण्डवाश्चैव
किमकुर्वत सञ्जय""")
# METER: Anushtubh
```

## Results (`python evaluate.py`)

| Meter | Correct | Accuracy |
|---|---|---|
| Anuṣṭubh (Gītā) | 109 / 110 | 99.1% |
| Mandākrāntā (Meghadūta) | 24 / 30 | 80.0% |
| **Overall** | **133 / 140** | **95.0%** |

Most Meghadūta failures have pādas of 15, 16 or 18 syllables instead of 17, which points to defects in the copied source text.

### Held-out test (`python build_heldout.py`, then `python evaluate.py heldout_verses.csv`)

With `scansion.py` and `meters.py` frozen, the tool identifies **69 / 69** new Gītā verses (chapters 4–5) as Anuṣṭubh. Twelve of them contain a vipulā pāda; without the vipulā rule the score is 57 / 69. Note: `evaluate.py` writes `results.csv`, so rename it to `heldout_results.csv` after this run and re-run `python evaluate.py` for the development set.

### Held-out test (`python build_heldout.py`, then `python evaluate.py heldout_verses.csv`)

The code was frozen before these verses were collected.

| Meter | Correct | Accuracy |
|---|---|---|
| Anuṣṭubh (Gītā 4–5) | 69 / 69 | 100.0% |
| Mandākrāntā (Meghadūta 1.31–1.60) | 17 / 30 | 56.7% |
| **Overall** | **86 / 99** | **86.9%** |

All 13 failures come from the input text, not the scanner or the meter templates: typos in the Wikisource copy, or the halant-repair rules (written on Meghadūta 1.1–1.30) adding or missing a halant. Without any halant repair, 0 of these 30 Meghadūta verses can be identified. See `heldout_error_analysis.csv`.

### Other meters on real verses (`python build_stotras.py`, then `python evaluate_stotras.py`)

The code was not changed after seeing these verses. Each label is the meter the whole text is written in.

| Meter | Text | Correct |
|---|---|---|
| Śikhariṇī | Saundaryalaharī 1–40 | 40 / 40 |
| Vasantatilakā | Lakṣmīnṛsiṃha Karāvalamba 1–17 | 17 / 17 |
| Bhujaṅgaprayāta | Subrahmaṇya Bhujaṅgam 1–33; Bhujaṅgaprayātāṣṭaka 1–8 | 31 / 33; 7 / 8 |
| Sragdharā | Śivāparādhakṣamāpaṇa 1–11 (verses with the refrain) | 10 / 11 |
| Upajāti family (Indravajrā, Upendravajrā, Upajāti) | Raghuvaṃśa canto 2, 1–74 | 68 / 74 |
| **Total** | | **173 / 183 (94.5%)** |

The 74 Raghuvaṃśa verses came out as Upajāti 59, Indravajrā 7, Upendravajrā 2 (6 failed). Of the 10 failures, 9 are typos in the online source text (e.g. तथेइति for तथेति, गाङ्गातीरे for गाङ्गतीरे, सुधावर्षिंवंशी for सुधावर्षिवंशी) and 1 is a scanner gap: the vowel ḷ in क्लृप्तं (kḷptam) is read as a k-l conjunct. Raghuvaṃśa gives two pādas per line, so each line was cut after 11 syllables.

### Comparison with Chandojñānam (`python compare_chandojnanam.py`, needs `pip install chanda`)

Both tools scored by the same rule (the meter must be found on every line), using Chandojñānam's `analyze_line` with default settings:

| | This tool | Chandojñānam (chanda 1.1.0) |
|---|---|---|
| Anuṣṭubh | 109 / 110 | 84 / 110 |
| Mandākrāntā | 24 / 30 | 16 / 30 |
| Total | 133 / 140 (95.0%) | 100 / 140 (71.4%) |

The differences come from vipulā Anuṣṭubh lines and from split-sandhi spelling (a word-final consonant with virāma before a vowel, e.g. प्रियसखम् अमुं). On the held-out set (`python compare_chandojnanam.py heldout_verses.csv heldout_results.csv heldout_comparison.csv`): this tool 86 / 99 (86.9%), Chandojñānam 64 / 99 (64.6%). All 22 disagreements again come from the same two causes: the 12 Gītā verses with a vipulā line, and 17 Meghadūta pādas with split-sandhi spelling.

Chandojñānam's verse mode and fuzzy matching were not tested. Results are in `comparison.csv` and `heldout_comparison.csv`.

### Ablation and noise test (`python ablation.py`)

| Setting | Total accuracy |
|---|---|
| Full model | 133 / 140 (95.0%) |
| No vipulā forms | 108 / 140 (77.1%) |
| No pāda-final rule | 116 / 140 (82.9%) |
| No conjuncts across word boundaries | 108 / 140 (77.1%) |

The edit-distance fallback names the true meter for 140 / 140 clean verses, and for 100% / 92.4% / 82.9% of verses with 1 / 2 / 3 random typos (mean of 5 runs).

## Limitations

- IAST input is tested by round trip (Devanagari → IAST → scan gives the same result on all 604 lines, and the same accuracy), not yet on texts originally typed in IAST.
- Śālinī, Śārdūlavikrīḍita and Mālinī are not yet tested on real verses (only against their definitions). Upendravajrā alone appears in only 2 verses.
- The vocalic ḷ (as in क्लृप्त, kḷpta) is not handled: the scanner reads it as a l-conjunct.
- The vipulā rules were added after testing on the same verses, so 95.0% is a development result, not a held-out test result.
- Only varṇa-vṛtta (syllable-count) meters are supported; mātrā-vṛtta meters are not.

## Sources

- Gītā text: sanskritdocuments.org. Meghadūta text: Sanskrit Wikisource.
- Related tools: Chandojñānam (Terdalkar & Bhattacharya, 2023) and Skrutable (Neill, 2023).
