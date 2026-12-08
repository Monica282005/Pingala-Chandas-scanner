# Pingala-Chandas-scanner

Rule-based Python tools for Sanskrit prosody (chandas), following Piṅgala's Chandaḥśāstra:

1. **Scansion**: split a Devanagari verse into syllables and mark each one laghu (L) or guru (G).
2. **Piṅgala's procedures**: prastāra, saṅkhyā, naṣṭa and uddiṣṭa, with a check that mātrā patterns follow the Fibonacci numbers and that the Meru-prastāra gives the binomial coefficients.
3. **Meter identification**: match a scanned verse against 8 varṇa-vṛtta meters, with an edit-distance fallback when nothing matches exactly.

## Files

| File | What it does |
|---|---|
| `scansion.py` | `scan(text)` returns the L/G pattern of a Devanagari line |
| `pingala.py` | `prastara(n)`, `sankhya(n)`, `nasta(n, row)`, `uddista(pattern)`, `matra_patterns(m)`, `patterns_with_k_gurus(n, k)` |
| `meters.py` | Meter templates and `identify(text)` (one pāda per line) |
| `evaluate.py` | Runs `identify` on `verses.csv` and writes `results.csv` and `confusion_matrix.csv` |
| `lakshana_check.py` | Checks each template against its gaṇa formula and defining line in the Vṛttaratnākara; writes `lakshana_verses.csv` |
| `build_dataset.py` | Script used to build `verses.csv` from the raw source texts (the raw texts are not included) |
| `verses.csv` | Test set: 140 verses (110 Bhagavad Gītā, Anuṣṭubh; 30 Meghadūta, Mandākrāntā) |
| `compare_chandojnanam.py` | Runs Chandojñānam on `verses.csv` and compares it with this tool; writes `comparison.csv` |
| `ablation.py` | Ablation (one rule switched off at a time) and random-typo noise test; writes `ablation_results.csv` |
| `to_verify.csv` | 8 four-pāda Gītā verses whose meter is not stated in the source; not used in the results |

## Meters covered

Anuṣṭubh (with vipulā variants), Indravajrā, Upendravajrā (mixed pādas reported as Upajāti), Śālinī, Vasantatilakā, Bhujaṅgaprayāta, Mandākrāntā, Śārdūlavikrīḍita.

## How to run

Requires Python 3. No extra packages are needed.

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

### Comparison with Chandojñānam (`python compare_chandojnanam.py`, needs `pip install chanda`)

Both tools scored by the same rule (the meter must be found on every line), using Chandojñānam's `analyze_line` with default settings:

| | This tool | Chandojñānam (chanda 1.1.0) |
|---|---|---|
| Anuṣṭubh | 109 / 110 | 84 / 110 |
| Mandākrāntā | 24 / 30 | 16 / 30 |
| Total | 133 / 140 (95.0%) | 100 / 140 (71.4%) |

The differences come from vipulā Anuṣṭubh lines and from split-sandhi spelling (a word-final consonant with virāma before a vowel, e.g. प्रियसखम् अमुं). Chandojñānam's verse mode and fuzzy matching were not tested. Results are in `comparison.csv`.

### Ablation and noise test (`python ablation.py`)

| Setting | Total accuracy |
|---|---|
| Full model | 133 / 140 (95.0%) |
| No vipulā forms | 108 / 140 (77.1%) |
| No pāda-final rule | 116 / 140 (82.9%) |
| No conjuncts across word boundaries | 108 / 140 (77.1%) |

The edit-distance fallback names the true meter for 140 / 140 clean verses, and for 100% / 92.4% / 82.9% of verses with 1 / 2 / 3 random typos (mean of 5 runs).

## Limitations

- Input must be Devanagari. IAST input, candrabindu and avagraha are not fully handled.
- Only Anuṣṭubh and Mandākrāntā are tested on real poetry. The other six meters are checked only against their defining lines in the Vṛttaratnākara.
- The vipulā rules were added after testing on the same verses, so 95.0% is a development result, not a held-out test result.
- Only varṇa-vṛtta (syllable-count) meters are supported; mātrā-vṛtta meters are not.

## Sources

- Gītā text: sanskritdocuments.org. Meghadūta text: Sanskrit Wikisource.
- Related tools: Chandojñānam (Terdalkar & Bhattacharya, 2023) and Skrutable (Neill, 2023).
