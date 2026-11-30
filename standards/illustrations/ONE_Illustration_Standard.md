# ONE Illustration Standard

**Version 1.0 · 30 November 2026 · Owner: Information Management Lead (ACE-DOC system)**

How ONE documents carry diagrams, charts, tables and photographs: what goes inside the Word file, what lives beside it, how every figure and table is numbered and captioned, and the visual theme all diagrams share. It applies to every controlled document in `finals/` and `manuals/`, and to every new document written to the ONE Document Standard.

Sister standards: **ONE Icon Standard** (`standards/icons/`, the colour of each OMS element and function), **ONE Data Standard** (`standards/data/`, data behind charts), **ONE Document Standard** (`protocol/`, the publishing rules).

---

## 1 Three kinds of illustration

| Kind | What it is | Where it lives | Format |
|---|---|---|---|
| **Diagram** | A flow, life cycle, hierarchy, matrix, bow-tie, cycle or schematic drawn from the document's own text | **Inside the Word file**, in line with the text | Vector (SVG) with a small PNG copy for old readers |
| **Chart** | Numbers drawn as bars, lines or bands (intervals, limits, periods) | **Inside the Word file**, in line with the text | Vector (SVG), same as a diagram |
| **Photograph** | A real-looking picture of ACE people, places or equipment | **Outside the Word file**, in `finals/images/` | JPG. The Word file holds only a standard placeholder |

The rule behind it: **only vector graphics go inside Word files.** They stay sharp at any size, cost a few kilobytes and keep the Word files small and fast to process. Photographs are large, change more often and are made separately, so they live in their own folder and are joined to the document by an ID.

## 2 Where things live

| Path | What it holds |
|---|---|
| `standards/illustrations/ONE_Illustration_Standard.md` | This standard |
| `standards/illustrations/one-diagram-theme.json` | **The theme.** Canvas, fonts, sizes and every colour a diagram may use |
| `standards/illustrations/kit/one_svg.py` | Drawing kit: boxes, cards, chevrons, arrows, diamonds, pills, the photo placeholder |
| `standards/illustrations/kit/one_word.py` | Puts a figure or placeholder into a Word file and numbers all captions |
| `standards/illustrations/kit/apply.py` | Runs everything: draws each document's diagrams, places them and the photo slots, numbers every figure and table |
| `standards/illustrations/figures/<DOCUMENT-ID>.py` | The diagrams for one document: how each is drawn, where it goes, its caption and alt text |
| `standards/illustrations/figures/svg/<DOCUMENT-ID>/` | The vector source of each diagram, written by `apply.py` |
| `finals/images/image_register.csv` | **The image register**: one row per photograph slot (IMAGE-NNNN) |
| `finals/images/IMAGE-NNNN.jpg` | The photograph for a slot, once made |

## 3 Numbering and captions

Captions follow the Word convention (References > Insert Caption).

1. **Figures** are numbered *Figure 1, Figure 2…* in document order. Diagrams, charts and photographs share one sequence.
2. **Tables** are numbered *Table 1, Table 2…* in document order.
3. A **figure caption sits directly below** the figure. A **table caption sits directly above** the table and is kept with it on the page.
4. Captions use the **Caption** style and a Word **SEQ field** for the number, so Word renumbers them when figures or tables are added or moved (select all, F9).
5. Caption text: `Figure 3. Sentence case, saying what the reader sees.` The number is followed by a full stop and one space. Name the thing, not the document ("Isolation methods in order of security", not "Isolation figure").
6. Not numbered: the cover tables, the document control, revision history and approval tables, and the document map. Single-cell boxes used for layout are not tables.
7. Refer to a figure or table in the text by its label: "see Figure 2", "Table 4 lists…". When numbers change, the text references change with them.

## 4 Size and placement

- **In line with text, never floating**, centred, at the **full text width** (6.6 in on the ACE template). Height follows the drawing.
- Placed **after the paragraph it illustrates**, or at the end of a section when it summarises the whole section. Never inside a table cell and never between a heading and its OMS tag line.
- The picture paragraph is kept with its caption so they never split across a page.
- Every figure has **alt text** (Word: right-click > View Alt Text): one or two sentences saying what the figure shows, written for someone who cannot see it.

## 5 The ONE diagram theme

All values are in `one-diagram-theme.json`. Change the theme file, re-run `apply.py`, and every diagram follows.

**Canvas.** Every diagram is drawn 1,600 units wide and printed at 6.6 in, so 32 units ≈ 9.5 pt. Height is whatever the content needs; aim for 500 to 900 units.

**Type.** Segoe UI (DejaVu Sans or Arial as fallback). Labels 30 units, small text 25, headings 34. Nothing below 22 units (about 6.5 pt). Bold for names, regular for descriptions. Sentence case throughout; capitals only for small column labels ("WHO MAY ACCEPT IT").

**Colour** (one meaning per colour in any one diagram):

| Use | Colours |
|---|---|
| Structure and emphasis | ACE teal `#0B5563`, navy `#17262E`, accent orange `#E07A1F` (flows, highlights, "you are here") |
| Sequences of steps or levels | The sequence list in the theme (teal, blue, green, olive, gold, orange, violet, slate) |
| OMS elements | The fixed element colours from the ONE Icon Standard, element 1 to 10 |
| Functions and lanes | The function colours from the ONE Icon Standard |
| Risk rating | Low `#9ACFA8`, Medium `#F3D97A`, High `#F0A86F`, Very High `#D9605F`, exactly as the portal matrix |
| Status | Green, amber, red only for status (health, category, overdue). Never to name a thing |
| Text and lines | Ink `#17262E`, secondary `#4E5F68`, muted `#7D8D95`, rules `#D5DDE0`, panels `#EEF1F2` |

White text on dark fills, ink on light fills (the kit chooses automatically).

**Shapes.** Rounded rectangles (radius 14) for things and roles; chevrons for ordered steps; cards (coloured header band, white body) for a named item with a short explanation; diamonds only for decisions; pills for short labels and section references (§4.2); circles with a number for numbered rules. Connectors are 4 units wide, ink-grey; flows that carry the main sequence are accent orange. No drop shadows, gradients, 3D or clip art.

**Inside the figure, never:** a title (the caption is the title), logos, real company names, people's names, page furniture, or text smaller than 22 units.

## 6 Diagram types and when to use them

| Type | Use it for | Example in ACE |
|---|---|---|
| Chevron flow | An ordered sequence with an owner per step | Permit lifecycle (ACE-COW-PRC-001) |
| State cards | Statuses and what moves a record from one to the next | MOC states (ACE-MOC-PRC-001) |
| Hierarchy or pyramid | Levels with an authority at each | Document hierarchy (ACE-DOC-STD-001) |
| Matrix | Two ratings that combine into one | ACE Risk Matrix (ACE-RSK-STD-001) |
| Ladder or steps | Ordered levels of strength, maturity or escalation | Isolation methods, process maturity |
| Bands | Nested limits around a target | Operating limits and IOWs (ACE-OPS-PRA-001) |
| Bar chart | Periods, intervals or quantities compared | RBI intervals, deviation periods |
| Cycle | A repeating process with no end state | Risk management process |
| Bow-tie | Threats, barriers, top event, consequences | CPF loss of containment (ACE-PSM-STD-001) |
| Hub | One thing and everything it must link to | The control as the hinge (ACE-RSK-PRA-001) |
| Schematic | A simplified physical arrangement | Well barrier envelopes (ACE-WEL-PRA-001) |

A diagram earns its place only when it shows something the text cannot show as quickly: order, structure, proportion, escalation or connection. **Do not draw a table again as a picture**, and do not add diagrams to fill space. Most documents need none, some need two or three.

## 7 Content rules

1. A figure **shows what the document already says**. It never adds, changes or relaxes a requirement. The binding statement stays in the text, in its ODS style.
2. Every value, period, role and name of a step in a figure is **identical to the text**. When the text changes, the figure changes in the same revision.
3. Give the **section reference** (§5.2) on a figure when it summarises several sections, so the reader can go to the rule.
4. Examples are marked as examples ("e.g. Compressor K-101", "Simplified production well for illustration").
5. Use ACE names only (sites, systems, registers, roles). No real company, product or person.

## 8 Photographs

### 8.1 The placeholder

Every photograph slot in a Word file holds the same **standard placeholder**: a light grey panel with a dashed border, a simple picture symbol, the words *Photograph to be inserted* and the slot ID (for example `IMAGE-0007`). It is 16:9, full text width, with a normal figure caption below it. The picture in Word is named with the slot ID (Word: Selection Pane), which is how ONE finds it.

The Word file **keeps the placeholder** even after the photograph exists. The photograph is never pasted into the document.

### 8.2 The image register

`finals/images/image_register.csv`, one row per slot:

| Column | Meaning |
|---|---|
| `image_id` | `IMAGE-` and four digits, issued in order, never reused |
| `doc_id` | The document the slot is in |
| `section` | The section heading the slot sits under |
| `anchor_text` | The start of the paragraph the slot follows (used to place it) |
| `position` | `after` (the slot follows the anchor paragraph) |
| `caption` | The caption text (without "Figure n.") |
| `description` | The brief for whoever makes the photograph: scene, people, equipment, light |
| `shot` | Format: landscape 16:9, at least 1600 px wide, JPG |
| `alt` | Alt text for the photograph |
| `status` | `placeholder` until the file exists, then `supplied` |
| `file` | The file name once supplied, e.g. `IMAGE-0007.jpg` |

### 8.3 Making and filling a photograph

1. Make the photograph from the `description` and `shot` in the register.
2. Save it as `finals/images/<image_id>.jpg` (PNG or WebP also accepted). Landscape 16:9, at least 1600 px wide, under 600 KB.
3. Set the row's `status` to `supplied` and `file` to the file name.
4. Push. The portal build puts the photograph where the placeholder was, with the same caption and number. The Word file is not opened or changed.

**Style for every ACE photograph.** Caribbean light (early morning or golden hour), real-looking industrial or office settings, people in correct PPE for the setting (coveralls, hard hat, safety glasses, gloves; life jackets on the water), a natural mix of Trinidadian men and women, calm and competent rather than posed. No visible brand names, logos or readable text, no real company or place that can be identified, and no real person who could be recognised. Colour leaning gently to ACE teal and orange.

## 9 Making and changing diagrams

Diagrams are drawn by script so that they all follow the theme and can be redrawn at any time.

1. Write or edit `standards/illustrations/figures/<DOCUMENT-ID>.py`. Each diagram is a short function using the kit, plus an entry in `FIGS` with its `name`, `anchor` (the paragraph or table it follows), `caption` and `alt`.
2. Run, from the repository root, against a clean copy of the documents (the files as they were before illustration, e.g. taken from git):

   ```
   python standards/illustrations/kit/apply.py <clean-folder> <out-folder>
   ```

   It prints one line per document, for example
   `ACE-MOC-PRC-001  diagrams added 2, photo slots 1; now Figures 1-3, Tables 1-16; text references renumbered 0`
   and ends with `Done: 42 documents, 23 diagrams added, 30 photo slots, 0 not placed`.
3. Check the pages, then copy the files from `<out-folder>` to `finals/`.

A diagram can also be made by hand (Visio, PowerPoint, draw.io, Inkscape) as long as it follows the theme and is **inserted as SVG** (Word: Insert > Pictures > the .svg file). Word stores the SVG and makes its own fallback copy.

## 10 Checks

| Check | Where |
|---|---|
| No linked pictures, no unused media, file under 2 MB | Gateway rule G14 (ONE Document Standard) |
| Every figure and table has a numbered caption in the Caption style | Author self-check; `apply.py` numbers them |
| Photograph slots and how many are filled | Portal build line: `Photograph slots: 30 in documents, 4 filled from finals/images, 26 still showing the placeholder` |
| Pictures shown in the library | Portal build line: `Document pictures: … shown …` |

## 11 Revision

Changes to the theme or this standard are made by the Information Management Lead with the OMS Manager, and recorded below.

| Version | Date | Change |
|---|---|---|
| 1.0 | 30 Nov 2026 | First issue: vector-only Word figures, numbered captions, ONE diagram theme and kit, photograph placeholders and image register |
