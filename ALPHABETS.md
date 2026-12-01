# Confu in every alphabet

Confu started with the Latin capitals, but its rules aren't Latin. A square cell, strokes one third thick, half and quarter curves, and shapes read by their outline can travel to any script. This page is for people who want to take Confu home to theirs.

**Draw it here, and it ships as Confu.** "Confu" is a Reserved Font Name, so versions published elsewhere need a different name. Alphabets contributed to this repo become part of the official family, with your name on them.

## Become an ambassador

Each new alphabet needs an **ambassador**: someone who reads it natively and leads its design. Ambassadors:

- open a [new alphabet](../../issues/new?template=new-script.md) issue and become its point person,
- decide what to draw first and how Confu's rules bend for their script,
- review letters from other contributors in that script,
- are credited on the [progress board](GLYPHS.md) and in every release that ships their alphabet.

You don't need to be an expert type designer. You need to know what your letters should feel like to someone who grew up reading them. Teams are welcome: one person can lead, and friends can help draw.

## Translating the rules

| Confu rule | What it means in another script |
| --- | --- |
| **Square cell** | Each letter sits in a square. Wide scripts (Hangul, kana, hanzi) can use the full 1000-unit em square instead of the 720-unit cap height. |
| **One-third stems** | The main strokes are a third of the cell. In dense characters, take a third of the *part* of the cell the stroke lives in. |
| **Half and quarter curves** | Use only these two radii (or scale them together). Avoid free-form curves. |
| **Solid, no closed counters** | Fill the counters and cut notches or wedges from an edge. Where that would make letters unreadable, keep the counter open as a wedge rather than closing it. |
| **Soft cut** | The italic is the same drawing with rounded corners. Draw it once the upright works. |

When a rule fights legibility, **legibility wins**. Explain your choice in the issue and the ambassador decides.

---

## Chinese (hanzi)

> 中文：想让 Confu 说中文吗？来当中文大使吧！

Every Chinese character already lives in a square, which makes hanzi one of the most natural homes for Confu. There are thousands of characters, so we **curate**: Confu is a display font, so the goal is a set people actually put on posters, titles and thumbnails.

**Step 1, the starter set (20 characters, tracked on the [progress board](GLYPHS.md#chinese-starter-set)):**

| Numerals | Everyday characters |
| --- | --- |
| 一 二 三 四 五 六 七 八 九 十 | 人 大 小 中 日 月 山 口 田 木 |

These are almost all straight strokes and boxes, so they're ideal for working out the Confu "accent" in Chinese: how thick a stroke is when three of them stack in 三, how 口 and 田 handle a closed box (fill it? open a wedge?), and how the hook and sweep strokes become half and quarter curves.

**Step 2, a display set (about 100 to 300 characters).** The ambassador picks them: greetings, common title words, numbers, festive characters such as 福 and 春, and the characters people request most. Simplified and traditional forms can share components.

**Design notes:**

- Use the full **1000 × 1000** em square. Leave about 60 to 80 units of breathing room on each side.
- One-third strokes are too heavy for complex characters. Take a third of the *zone* the stroke lives in, and keep stroke weight consistent across the set.
- Radicals repeat a lot (氵, 口, 木, 亻…). Draw them once as components and reuse them.

## Korean (Hangul)

> 한국어: Confu를 한글로 만들어 볼래요? 한글 앰배서더가 되어 주세요!

Hangul builds every syllable from a few parts (jamo) arranged inside a square, which is very close to how Confu itself works. That makes Korean a great fit.

**Step 1, the 24 basic jamo (tracked on the [progress board](GLYPHS.md#korean-jamo)):**

| Consonants (14) | Vowels (10) |
| --- | --- |
| ㄱ ㄴ ㄷ ㄹ ㅁ ㅂ ㅅ ㅇ ㅈ ㅊ ㅋ ㅌ ㅍ ㅎ | ㅏ ㅑ ㅓ ㅕ ㅗ ㅛ ㅜ ㅠ ㅡ ㅣ |

These are the standalone (compatibility) jamo you see in text like ㅋㅋㅋ and ㅎㅎ. On their own they're already useful for titles, and they define the Confu style for Korean: ㅇ as a solid circle with a notch, ㅁ as a solid square, how the strokes of ㅂ and ㅍ stack.

**Step 2, syllables.** Real Korean words need composed syllables (가, 한, 글…). Each jamo needs a few size and position variants depending on where it sits in the syllable block. Draw a small set of syllables by hand first (for example the ones in 안녕하세요, 사랑해 and 한글) to find the proportions. Then the tooling can help: a script that composes syllables from positioned jamo is a great project for a tools contributor. Open an issue labelled `tools` if you'd like to build it.

## Cyrillic

> Українська: Хочеш, щоб Confu заговорив українською? Долучайся!<br>
> Русский: Хочешь кириллицу в Confu? Стань послом своего алфавита!

Cyrillic is the quickest new script to start, because 11 capitals reuse Latin shapes.

**Quick wins (minutes each):** `А В Е К М Н О Р С Т Х` are components pointing to the Latin letters. Great first pull requests.

**The real design work:**

| Letters | What makes them interesting |
| --- | --- |
| Б Г П Л И Й | Close relatives of Latin shapes: reuse stems and bowls |
| Ж Ш Щ Ы Ю | Many strokes in one square cell. Do they get a wider cell, or thinner stems? |
| Д Ц Щ | Need a descender below the baseline (like the comma, about −120) |
| З Э Я Ф У Ч Ъ Ь | New curves and lobes from Confu's half and quarter radii |
| Ё Є І Ї Ў Ґ | Ukrainian, Belarusian and others. Diacritics are shared with the Latin accents |

All 38 tracked capitals are on the [progress board](GLYPHS.md#cyrillic-capitals). Serbian, Macedonian, Kazakh, Mongolian and other extensions are welcome next: open an issue with the letters your language needs.

---

## Where to start, script by script

| Script | Suggested first set | Notes |
| --- | --- | --- |
| **Chinese (hanzi)** | The 20-character [starter set](#chinese-hanzi) | Curate a display set. Use the full 1000-unit square. |
| **Korean (Hangul)** | The 24 basic [jamo](#korean-hangul) | Syllables are composed from jamo inside a square, close to Confu's own logic. |
| **Cyrillic** | Б Г Д Ж З И Й Л П У Ф Ц Ч Ш Щ Ъ Ы Ь Э Ю Я | 11 capitals reuse Latin shapes. See [Cyrillic](#cyrillic). |
| **Greek** | The 10 capitals with no Latin twin: Γ Δ Θ Λ Ξ Π Σ Φ Ψ Ω | The other 14 reuse Latin shapes as components. Δ and the solid A need telling apart; the ambassador decides how. |
| **Japanese kana** | 46 katakana, then 46 hiragana | Full 1000-unit square. Katakana's straight strokes suit Confu especially well. Kanji can share the Chinese work. |
| **Arabic** | Isolated forms of the 28 letters | Arabic joins letters and changes their shape by position. Start with isolated forms for logos and titles; joining forms come later. Right to left. |
| **Hebrew** | The 22 letters and 5 final forms | Right to left. The square letterforms suit Confu's cell well. |
| **Devanagari** | Vowels, consonants, then common conjuncts | The headline (shirorekha) can be a one-third bar across the top of the cell. |
| **Armenian, Georgian, Thai, Ethiopic and more** | The alphabet's capitals or core letters | Open an issue and tell us what your script needs. |

## Technical notes

- Name glyphs with standard names or `uniXXXX` (`uni0416` for Ж, `uni3131` for ㄱ, `uni4E00` for 一). The importer does this for you when you list the characters: `--chars "ㄱ ㄴ ㄷ"`.
- Characters for the em-square scripts (hanzi, Hangul, kana) are drawn on the same grid template. Tell the maintainers in your issue and the importer can be set to the full em square for them.
- Right-to-left and joining scripts will need OpenType features. Draw the shapes first; the tooling will grow with you.
- The build picks up new Unicode values automatically and marks the right scripts in the font's tables, so apps know Confu supports your language.

Don't see your script here? That's an invitation. [Open an issue](../../issues/new?template=new-script.md).
