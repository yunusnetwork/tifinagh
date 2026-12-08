# tifinagh

Write Tamajaq (Tuareg) in **Tifinagh, region by region**, from the Latin spelling used by Prasse's *Dictionnaire touareg-français* (2003). One letter table, two identical implementations: JavaScript (browser + Node, no dependencies) and Python (standard library only).

Tifinagh is not one alphabet. The sign for *d*, *q*, *ɣ* or *ž* changes from Aïr to Ahaggar to Kidal, and the dot letters swap values between regions. This library encodes 12 regional sign sets plus Tamajaq in Arabic script, so a word comes out the way a reader from that region writes it.

```js
const TIF = require("./tifinagh.js");          // or <script src="tifinagh.js"> -> window.TIF
TIF.convert("tamajaq", "gof");                 // "ⵜⵎⵌⵗ"   Gofăt (Aïr)
TIF.convert("tamajaq", "ahg");                 // "ⵜⵎⵋⵈ"   Ahaggar
TIF.convert("ma təxallăkă ?", "gof", { finals: true, spaces: false });
TIF.convert("awal", "arb");                    // Arabic script, Sahel style
TIF.varieties;                                 // all region ids
```

```python
from tifinagh import convert
convert("tamajaq", "kid")                      # Kidal
```

## Regions

| id | region | source |
|---|---|---|
| `gof` | Gofăt (Aïr) | Kossmann 2011 p. 9, after Elghamis 2011 |
| `tch` | Tchin-tabaraden (Azawagh) | Elghamis 2011 pp. 64-65 |
| `ahg` | Ahaggar | Elghamis 2011, after Foucauld and Cortade |
| `tai` | Taïtoq | read by eye from Masqueray 1893 |
| `ght` | Ghat (Libya) | read from Nehlil's examples |
| `kid` `imi` `agf` `ans` `ayo` | Kidal, Imi-n-Tăboraq, Kăl-Ăgef, Kăl-Ansar, Kəl-Ayorou | Elghamis 2011 pp. 64-65 |
| `bf_sa` `bf_za` | Burkina Faso, Tamaghit and Tudalt | Sudlow 2008 pp. 32-33 |
| `arb` | Arabic script (Sahel) | Sudlow 2008 pp. 32-33 |

## Rules

* Consonants only; a doubled consonant is written once; a vowel between two equal consonants keeps both (`t-ăt` gives two signs).
* A word-final `a`, `ă`, `â` is the dot `ⴰ`. Option `finals`: final `i`/`e` as the y-sign, `u`/`o` as the w-sign.
* Emphatic letters use the region's own sign where it has one, else the plain sign; table gaps fall back to a related letter, then to the Aïr sign.
* Prasse's palatal `ty` / `dy` become the region's `č` / `ǧ` sign if it has one.
* Regional options in the table: word-final ligatures (`lig`, e.g. Taïtoq `nt`), a slanted `n` after vertical strokes (`slant`), any final vowel as the dot (`vdot`).
* `sg/pl` headwords are converted as two words. Hyphens join clitics to their word. Option `spaces: false` writes words run together, the traditional way.
* Where Unicode Tifinagh has no glyph with the printed shape, a look-alike symbol is used and listed in the table's `approx`.

## Tests

```bash
python tifinagh.py vectors      # 20,000 random words and phrases, all regions and options
node tests/parity.mjs           # the JS output must equal the Python output exactly
```

Built for [Awalăn](https://awalan.tdina.org), the Tuareg dictionary. Keyboards generated from the same table: [tifinagh-keyboards](https://github.com/yunusnetwork/tifinagh-keyboards).

MIT licence.
