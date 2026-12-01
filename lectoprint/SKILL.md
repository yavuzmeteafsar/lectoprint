---
name: lectoprint
description: "Turns slides or notes into an exam-ready study PDF: full notes, quick review or question bank; English, hybrid TR+EN or Turkish. Use for study PDF, ders PDF'i, sınav notu, hızlı tekrar."
dependencies: python>=3.8, reportlab>=4.0, matplotlib>=3.7, pdfplumber>=0.10, numpy, pillow
---

# Lectoprint

Lectoprint produces one kind of output: a printable study PDF built from the user's course material, with the reasoning flow **why → example → question**, not memorisation. Everything the skill needs is in this file, the two scripts in `scripts/` (`doc_builder.py`, `source_map.py`) and the short guides in `references/`, read only when a section points to them.

The goal: nothing in the source is skipped, every claim is traceable to a slide or page, and the PDF works as the last thing a student reads before an exam.

## 1. Start: ask once, then work

Before writing anything, ask the four questions below **in a single message**. Skip any question the user's request already answers ("make me a Turkish question PDF" answers 1 and 2). If the user says "you decide", use the defaults.

1. **Language mode** — "The default is English. Would you like hybrid (Turkish explanations with the English originals) or fully Turkish instead?" Default: `en`.
2. **Content type** — "Full lecture notes, a quick review, or questions only?" Default: full.
3. **Questions at the end** — only if the answer to 2 is *full lecture notes*: "Should I add the exam practice section at the end?" Default: yes. Quick review always includes questions; do not ask. The Check Yourself blocks after each topic (Section 4.5) are always included and are not part of this question.
4. **Figures** — only if the source contains slides or PDF pages with figures: "Should I include figures from the slides as screenshots?" Default: yes. Do not ask when the source is only the chat.

If the answer to 4 is **no**, tell the user in one sentence before starting, in the chosen language: *"No screenshots will be added. Figures that can be redrawn exactly (automata, graphs, networks) will still be drawn; for the rest the caption points to the source page."*

Also settle, usually from context without asking:
- **Topic title** — used on the cover, footer and file name.
- **Source** — uploaded files, project files, or this conversation. If the source is the conversation, carry every subtopic, question and example from it into the PDF.
- **Subject style** (mix if needed): conceptual/theoretical, programming, commands/workflow, exam preparation for a specific quiz (Section 6).

### 1.1 Reading the source

Slides are read as text first; only pages with visual content are looked at as images. Every figure still ends up in the PDF (Section 5).

1. Convert `.pptx` to PDF first: `soffice --headless --convert-to pdf`. Then run the source map with the builder's folder (Section 8 shows how to find it): `python3 <scripts>/source_map.py source.pdf map/`. If `pdfplumber` is missing, `pip install pdfplumber` first.
2. It writes `map/text.txt`, `map/pages.json` and overview sheets of 12 pages each, and prints the pages to open as images with the reason (image, drawing, visual content, little text, scanned page, sub/superscript, garbled text) and crop hints. `text.txt` has one `=== p.N ===` block per page with repeated header and footer text removed; `**x**` marks words that are bold or coloured in the source (the instructor's emphasis, a good guide to the keywords in the glossary and the questions), `^{x}` and `_{x}` mark super- and subscripts.
3. Read `map/text.txt` for all text. Do not open the whole PDF with a file reader and do not render pages that are not listed.
4. Open **every listed page** as an image: `pdftoppm -png -r 100 -f N -l N source.pdf map/pN`. Read figures and formulas on them closely; where the image and `text.txt` disagree, the image wins. If small text or a formula is hard to read, render that page again at `-r 150`.
5. If the source map says most pages have visual content, open every page as an image; there are no overview sheets then. Otherwise look at the overview sheets once. If a page that is not listed shows a figure, a photo, a chart or a table drawn as an image, open it too. When in doubt, open it: a missed figure costs more than an extra page.
6. If `text.txt` is almost empty or garbled (a scanned PDF), skip steps 3–5 and read every page as an image.
7. If the pages are already visible in the conversation, do not open them again; still run the source map for its crop hints.

## 2. Language modes

| | `en` (default) | `hybrid` | `tr` |
|---|---|---|---|
| Explanations | English | Turkish | Turkish |
| Source quotes (`src_box`) | Original only | Original English, then Turkish translation | Turkish only (translated if the source is English) |
| Technical terms | English | Kept in English; Turkish in parentheses at first definition | Turkish; English in parentheses at first definition |
| Questions and model answers | English | English (explanations around them in Turkish) | Turkish |
| Fixed labels (WARNING, Page, Contents…) | English | Turkish | Turkish |

Pass the mode to the builder: `Doc(..., lang="en" | "hybrid" | "tr")`. The builder switches the fixed labels; you write the content in the right language.

### 2.1 Terms

- **en**: use the source's terms as they are.
- **hybrid**: never translate a technical term that appears in English in the source. At its **first definition** add the Turkish in parentheses — "nondeterministic finite automaton (deterministik olmayan sonlu otomat)". After that, keep the English term even inside Turkish sentences — "Bu NFA'nın transition function'ı…", "ε-closure'u al". Do not repeat the parenthesis later.
- **tr**: the reverse. Use the established Turkish term and give the English once, at the first definition — "deterministik olmayan sonlu otomat (nondeterministic finite automaton, NFA)". Acronyms (NFA, DFA, CPU, SQL) stay as they are. If the source is already Turkish, quote it directly and add nothing.

### 2.2 Turkish text (hybrid and tr)

- Write real Turkish characters everywhere: ç ğ ı İ ö ş ü Ç Ğ Ö Ş Ü — cover, headings, table headers, box titles, captions.
- Upper case: i → İ, ı → I. Python's `.upper()` gets this wrong; write upper-case headings by hand.
- Suffixes after an apostrophe follow pronunciation: NFA'nın, DFA'yı, 3'ün, A'nın, C'nin.
- Text uses only the DejaVu fonts registered by the builder. Built-in PDF fonts (Helvetica, Times) cannot draw ğ ı İ ş.

### 2.3 All modes

- The markers in `map/text.txt` never reach the PDF: `^{x}` becomes `<super>x</super>` and `_{x}` becomes `<sub>x</sub>` (or the whole expression goes into `math()`); `**x**` only tells you the source emphasised x, so decide whether it deserves `<b>` and drop the asterisks.
- No Unicode sub/superscript characters (₀₁²); use `<sub>` and `<super>`. Symbols like ε δ Σ ∅ → ∪ draw directly.
- Display maths (integrals, sums, fractions, Greek-heavy formulas) go through `math()`, which renders LaTeX-style mathtext. `formula()` stays for step-by-step plain-text calculations and tables of values. It supports a LaTeX subset (matplotlib mathtext): no `\iff`, `\text{}` or matrices. Use `\Leftrightarrow`, `\mathrm{}`, and put matrices in a `grid()`. A parse error names the failing line.

## 3. Source discipline

- Use only the methods shown in the source (slides, book, recitations). Do not switch to an outside method the instructor may not accept.
- Quote definitions, theorems and question texts **verbatim** from the source and label them ("Week 4, slide 8", "Recitation 2 – Q1").
- Label everything that is not in the source: your own questions are **Original question**, filled-in gaps are **Assumption**. If the source says a result is "not shown here", say so and mark the solution as yours.
- If the source has a typo (wrong state name, missing brace), write the correct version and flag it in a `warn_box`.

## 4. Content types

### 4.1 Full lecture notes

Each topic section, in this order:

1. **What and why** — what the concept is, why it exists, how it connects to the previous one. Explanatory sentences, not terse bullets.
2. **Source definition** — `src_box`.
3. **Definition table** — `def_tbl` for concepts, parameters, flags.
4. **Examples** — every example in the source, none skipped. First the original text (`src_box` or `q_box`), then the solution.
5. **Step-by-step solution** — each step under its own `h3`. One operation per step; every intermediate result in a `grid` or `formula`/`math` box. Never jump to "the result is…"; show where each cell comes from.
6. **Figure** — if the source has a figure for this topic, it goes in before the solution (Section 5).
7. **Boxes** — traps in `warn_box`, shortcuts in `tip_box`, source comparisons in `info_box`.
8. **Check Yourself** — the section's question block with its answers right below it (Section 4.5).

After the topic sections: **Glossary**, then **Exam Practice** (if requested), then the **Key Points Summary** last (Section 4.4).

Style notes:
- **Programming**: explain what a code block will do before it, then walk through it line by line after it. No comments inside code blocks; the explanation lives outside. Parameters go in a `def_tbl`.
- **Commands/workflow**: before each command its purpose, then its flags in a table. Build a scenario: "you ran X, then Y, the result is Z". Show error output in its own block; lines starting with `!!` are drawn red.
- **Conceptual**: an analogy first, derivations step by step, and for each diagram say what it represents.

### 4.2 Quick review

For the night before the exam. The lecture part is about one third the length of full notes. Per topic:

- **Keep**: a Check Yourself block at the end with 2 definition, 2 true/false and 2 multiple-choice questions (Section 4.5); a 1–2 paragraph "what and why"; the main definitions in `src_box` (secondary ones go to the glossary); **one** worked example — the most representative one in the source — with its steps collected in a single `grid` or `formula`/`math` box instead of separate `h3` steps; **all** `warn_box` and `tip_box` content.
- **Drop**: second and later examples, separate `h3` step headings, analogies, long derivations.
- **Figures**: only the ones that belong to the kept example.

Then the Glossary (including the confused-pairs table), Exam Practice with the quick-review counts, and the Key Points Summary.

### 4.3 Questions only

A short cover and contents page, then straight into Exam Practice with the questions-only counts, then the Key Points Summary. No lecture sections and no glossary.

### 4.4 Glossary, Exam Practice and Summary

**Glossary** — `sec_hdr(no, title, bg=PRIMARY)`; title: *Glossary* / *Tanım Sözlüğü*.
- A short intro: definitions are verbatim from the source; bold words are the keywords an answer must contain.
- `info_box` "How to study this section": (1) read the term and say the definition in your own words, (2) compare with the definition and find the bold word you missed, (3) ask why that word is there. Give a concrete example from the topic.
- Every concept defined in the source, in source order, in one `grid`. Headers by mode — en: `["Term", "Definition", "Source"]`; hybrid: `["Term", "Definition (kaynaktaki İngilizce)", "Kaynak"]`; tr: `["Terim", "Tanım", "Kaynak"]`. Widths `[1.6, 4.6, 0.6]`, `mono_cols=[2]`. Distinguishing keywords in `<b>`. For concepts with drawing rules (e.g. UML relationships), include the rule.
- Subsection **Commonly confused pairs** (*Karıştırılan tanım çiftleri*): `["Pair", "Distinguishing point"]` / `["Çift", "Ayırt edici nokta"]`, written as `<i>A</i> vs <i>B</i>` using the source's own words. Put `d.add(CondPageBreak(9 * cm))` before it.

**Exam Practice** — `sec_hdr(no, title, bg=PRIMARY)`; title: *Exam Practice* / *Sınav Pratiği*. Fixed counts, regardless of how long the source is:

| Content type | True/False | Multiple choice | Open-ended (of which scenario) | Definition |
|---|---|---|---|---|
| Full lecture notes | 12 | 10 | 6 (2–3) | 10 |
| Quick review | 8 | 8 | 3 (1) | 8 |
| Questions only | 15 | 15 | 15 (6) | 15 |

- Start with an `info_box` "Note": whether the source has its own question bank, and that the questions here are Original.
- **Reuse the Check Yourself questions first.** For each of T/F, multiple choice and definition, call `k = d.practice_items("tf" | "mc" | "def", n)`: it prints up to n questions already written in the section checks, spread across sections, in this section's format, and returns how many it printed. Write new questions only for the remaining `n - k`, numbered from `k + 1`, and never repeat a reused question in other words. Open-ended questions are not in the checks, so they are always new. In questions-only mode there are no checks and `practice_items` returns 0.
- **True / False**: `q_box("T/F n", statement)` + `hl_box("<b>True/False.</b> short reason (slide n)")`. Balance True and False. Build false statements from the source's typical traps (numbers, line types, direction, "only one", "always").
- **Multiple choice**: `q_box("MC n", [question, "a) …", "b) …", "c) …", "d) …"])` + `hl_box("<b>Answer: x.</b> reason (slide n)")`. Include "which is NOT" and interpretation questions; spread the correct letters.
- **Open-ended**: `q_box("OE n" or "OE n (Scenario)", question)` + `hl_box([paragraphs], title="Model answer")`. Scenario questions ask for a diagram, model or decision for a given system, answered only with the source's notation.
- **Definition questions**: first an `info_box` "How to answer": write the source's definition with its keywords, then add an example or drawing rule from the source. Then `q_box("Definition n", "Define X / Distinguish X from Y")` + `hl_box(answer, title="Model answer")`. Choose the most important definitions or pairs; scoring keywords in bold.
- Keep each question with its answer: before each `q_box` add `d.add(CondPageBreak(...))` — T/F 3.5 cm, MC and Definition 6 cm, Open-ended 9 cm.
- Every answer rests only on source definitions and cites a slide or page.
- In `tr` mode labels become "D/Y n", "ÇS n", "AU n" / "AU n (Senaryo)", "Tanım n"; answer lines "Doğru/Yanlış", "Cevap: x", title "Model cevap".
- **Write each question type in its own file** (`part_tf.py`, `part_mc.py`, `part_oe.py`, `part_def.py`) and run them from `build.py`. Large banks do not fit in one response; splitting keeps every file complete.

### 4.5 Check Yourself

Every topic section of full notes and quick review ends with a Check Yourself block, so that the student tests a topic while it is fresh and the section checks together can replace most of a separate question bank.

- **Where**: after the last content of a topic section (`sec_hdr` with `DEEP`), before the next `sec_hdr`. Not after `h2` subsections. A topic section too short to support distinct questions (for example one definition and a box) shares one block with the next topic section, placed after the later one, with `covers="3–4"`; if it is the last topic section, it shares with the previous one.
- **Counts**, fixed per block: full notes 4 definition, 3 true/false, 3 multiple choice; quick review 2, 2, 2.
- **Layout**: all questions first without answers, then the Answers block directly below with every answer and its explanation. `section_check` draws both; do not build them from `q_box`/`hl_box`.
- **Scope**: only what has been covered in this section and earlier ones. Never ask about something explained later.
- **Definition questions**: "Define X", "What does it mean that…", "Distinguish X from Y". The answer is the source's definition with its keywords in `<b>`, plus one clause on why the keyword matters.
- **True/false**: balance True and False; build false statements from the source's typical traps (numbers, direction, "only one", "always", DFA/NFA-style swaps). A False answer must give the corrected statement.
- **Multiple choice**: four options, distractors taken from neighbouring concepts in the same section (the confusions a student would actually make), correct letters spread.
- **Explanations**: short but aimed at learning, usually one or two sentences. Say why the answer is right; for False give the correction; for multiple choice also say why the most tempting wrong option is wrong. End with the slide or page.
- **Language**: questions, options, answers and explanations follow the questions row of the table in Section 2 (English in `en` and `hybrid`, Turkish in `tr`); no Turkish hints in hybrid. The builder sets the block titles.

**Key Points Summary** — always the last section, `sec_hdr(no, title, bg=SUMMARY)`; title: *Key Exam Points* / *Sınav Kritik Noktaları Özeti*. One `hl_box` per point.

## 5. Figures

Every figure in the source must appear in the PDF, unless the user said no to figures. Describing a figure only in words loses direction, sign and label information.

- **Redraw** with `diagram()` when it can be reproduced exactly (automata, state diagrams, directed networks, simple graphs). Node names, arrow directions, labels and known/unknown distinctions must match the source.
- **Screenshot** everything else (circuits, function plots, curves, geometry, photos, complex illustrations, tables drawn as images) with `image()`. If unsure, screenshot; an approximate redraw is worse than a correct screenshot.
- **Cropping**: crop only the figure at high resolution: `pdftoppm -png -r 200 -f N -l N -x X -y Y -W W -H H source.pdf fig_sN` (X, Y, W, H in 200-dpi pixels). The source map prints these values for each detected figure; use them, and only render the page at low resolution to locate a figure that has no hint. Open the crop and check that labels, arrows and values are all inside and no extra text is; adjust and crop again if not.
- **Placement**: right after the `q_box`/`src_box` of the example it belongs to, before the solution steps. Repeat it if the solution needs it again.
- **Caption**: source and page — "Source: Week 4 Workbook, p.4 (screenshot)" or "(redrawn)".
- **Reading check**: verify everything read off a figure (polarity, arrow direction, axis values) by looking closely. If it is ambiguous, say so in a `warn_box` as an Assumption and include the screenshot anyway.
- If the user said **no** to figures: redraw what `diagram()` can reproduce; for the rest write a caption-style line "See source, p.N" where the figure would have been.
- Never invent figures. An extra explanatory drawing gets the caption "Not in the source, added for explanation".

## 6. Exam preparation for a specific quiz

When the user is preparing for a specific quiz (for example a question a friend described), read `references/quiz_prep.md` next to this file and follow it.

## 7. Verification

- Every result that involves calculation or an algorithm (conversion tables, traces, numeric answers, code output) is computed by a separate script and compared before it goes into the PDF. When you describe a language, test all short strings with a script.
- Code examples that can run are actually run.

## 8. Build

1. Find the builder that ships with this skill: `find / -path /proc -prune -o -name doc_builder.py -path "*lectoprint*" -print 2>/dev/null`. It sits in `scripts/` next to this SKILL.md. Create a working folder (e.g. `./lectoprint_<topic>/`) and copy it there **unchanged**; add new methods only if needed.
   If it is not found, the skill was installed without its `scripts/` folder, usually because SKILL.md was uploaded on its own or the zip was unpacked first. Do not rewrite the builder from memory, do not ask the user for a folder or file, and do not start the PDF. Send the installation message below in the user's language, then stop:

   > Lectoprint is installed incompletely: its PDF builder (`scripts/doc_builder.py`) is missing. This happens when only SKILL.md is uploaded instead of the zip. To fix it:
   > 1. In **Customize → Skills**, delete the current Lectoprint skill.
   > 2. Download **lectoprint.zip** from https://github.com/yavuzmeteafsar/lectoprint/releases/latest (not the "Source code" files).
   > 3. Do **not** unzip it. Safari may unzip downloads automatically; if you see a `lectoprint` folder instead of a zip, download it again with another browser.
   > 4. Go to **Customize → Skills → + → Create skill → Upload a skill** and upload the zip as it is.
   > 5. Come back to this chat and say "continue"; your earlier choices will be kept.
2. Write the content in `build.py` (and the `part_*.py` files) by calling `Doc` methods in order. Files are UTF-8.
3. `python3 build.py`.

### Doc API

| Method | Purpose |
|---|---|
| `Doc(path, footer_text, title, author, lang)` | The document. `lang`: `"en"` (default), `"hybrid"`, `"tr"`. `footer_text` is printed on every page. |
| `cover(title_lines, sub, info_lines, bottom)` | Cover page. 1–3 title lines. |
| `toc([(no, title), ...])` | Contents page. |
| `sec_hdr(no, text, bg=DEEP)` | Section bar. `bg`: `DEEP` (topic sections), `PRIMARY` (glossary, exam practice, source questions), `PDARK` (original question), `SUMMARY` (key points). |
| `h2`, `h3`, `body`, `bullets([..])`, `sp(h)` | Headings, paragraphs, lists. ReportLab mini-HTML works: `<b>`, `<i>`, `<sub>`, `<super>`, `<font color>`. |
| `src_box(orig, tr=None, src)` | Source quote. `orig` is the original text, `tr` its Turkish translation; the builder shows what the mode requires. String or list. |
| `q_box(label, lines)` | Question box. |
| `section_check(defs, tf, mc, covers=None)` | Check Yourself block plus its Answers block (Section 4.5). `defs`: `[(question, answer)]`; `tf`: `[(statement, True/False, explanation)]`; `mc`: `[(question, [a, b, c, d], "b", explanation)]`. `covers="3–4"` when two topic sections share a block. The questions are stored for `practice_items`. |
| `practice_items(kind, n, start=1)` | In Exam Practice: prints up to n stored check questions of `kind` (`"tf"`, `"mc"`, `"def"`) as `q_box` + `hl_box`, numbered from `start`; returns how many it printed. |
| `info_box(title, text)`, `warn_box(text)`, `tip_box(text)`, `hl_box(text, title)` | Coloured boxes; `text` is a string or a list of paragraphs. |
| `formula(lines)` | Monospace box for step-by-step calculations. |
| `math(lines, fs=13)` | Display maths: each line is a LaTeX mathtext string (`r"\int_0^1 x^2\,dx = \frac{1}{3}"`). |
| `def_tbl([(left, right), ...], w0)` | Two-column definition table. |
| `grid(header, rows, widths, mono_cols, hl_rows, red_rows, green_rows, caption)` | General table. Row colours: hl yellow (attention), red (rejected/error), green (accepted/correct). |
| `code_block_hl(code, lang, label)` | Dark+ highlighted code. `lang`: python, java, c, cpp, javascript, sql, bash, matlab, verilog, vhdl; anything else is uncoloured. Lines starting with `!!` are red. Long blocks split across pages. |
| `diagram(w, h, states, edges, caption)` | State diagram / directed network (see Diagrams below). |
| `image(path, width_frac, caption)` | Cropped figure or screenshot; `width_frac` of the text width (default 0.75), shrunk to fit the page height. |
| `page_break()`, `build()` | Page break, write the PDF. |

### Diagrams

Before the first `diagram()` call, read `references/diagrams.md` next to this file: state and edge format, bends, loops and label placement.

## 9. Check and deliver

1. Preview: `build()` prints the pages that hold diagrams, tables, images, code or maths and writes them to `out.pages.json`. Render all pages at `-r 40`, combine them into sheets of 12 (4 columns) with PIL and look at each sheet for layout. Open at `-r 110` only the pages `build()` listed and any page where a sheet shows a problem. Check for overflowing text, broken tables, overlapping diagram labels, loop labels outside their box, empty pages. **Check Yourself check**: every topic section (or shared pair) ends with exactly one block with the counts of Section 4.5, and the Answers block follows it. **Figure check**: count the figures in the source and confirm each one is in the PDF (drawn, screenshot, or "see source" line), and that crops are complete and legible.
2. Language check: `pdffonts out.pdf` must list only embedded DejaVu fonts for text. In hybrid and tr modes `pdftotext out.pdf -` must not contain ASCII-flattened Turkish such as "Donusum", "Adim", "icin", "cunku". In tr mode there must be no untranslated English sentences outside acronyms and the parenthesised first definitions. In every mode it must not contain the source-map markers `**`, `^{` or `_{`.
3. Fix and rebuild if needed.
4. Copy the PDF to the outputs folder with a meaningful name (e.g. `Automata_NFA_to_DFA_QuickReview.pdf`) and send it to the user.
5. In the reply, state only the page count, the sections covered and any assumptions. Do not repeat the content.
