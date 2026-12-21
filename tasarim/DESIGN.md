# Design DNA: "The Reading Room"

The site is the working desk of one analyst who reads Turkish insurance and automotive
data from inside a claims and supplier network. The design borrows from the materials
of that work: monthly association bulletins (TSB, ODMD), loss and premium tables,
supplier scorecards, and the navy and amber LinkedIn visuals Mesut already publishes.
The goal is a personal publication, not a CV and not a consultancy site.

The site does not publish this folder (see the workflow `cp` line). It is the reference
for anyone who changes `assets/style.css`, `assets/site.js` or the templates in `build.py`.

## 1. Design system (tokens)

| Token | Light | Dark | Role |
|---|---|---|---|
| `--paper` | `#F2F3F0` | `#0B1528` | Page background. Cool grey paper, chosen so it doesn't read as cream |
| `--paper-2` | `#E8EAE5` | `#101D36` | Recessed panels, tables, code |
| `--ink` | `#12244A` | `#E9EDF3` | Text and headlines. Brand navy taken from the cover images |
| `--ink-2` | `#4F5B6E` | `#A3AFC2` | Secondary text (contrast ≥ 6:1 on paper) |
| `--rule` | `#CDD2D8` | `#23365C` | Structural rules only (tables, ledger rows) |
| `--signal` | `#F2A541` | `#F2A541` | Brand amber from the covers. Data marks and the focus state. Never body text on paper |
| `--signal-ink` | `#9A5A00` | `#F5B964` | Amber that is dark enough for text on paper |
| `--down` | `#B23A2E` | `#F08A7E` | Contraction and negative values |
| `--night` | `#12244A` | `#0E1A31` | The data band, the same colour as the cover images |

Topic hues are muted so they sit with navy and amber. Each topic also has its own line
motif, so colour is never the only signal:

| Topic | Category key(s) | Hue | Motif |
|---|---|---|---|
| Insurance | Sigorta | `#2F6E94` | stacked layers (risk tranches) |
| Automotive | Otomotiv | `#A2461F` | odometer arc with ticks |
| Procurement & supplier management | Tedarik | `#765C12` | supplier nodes around a hub |
| Service network optimization | tag `servis-agi` | `#3B7A68` | dot grid with a route through it |
| Business & leadership | Liderlik, Pazarlama, Ekonomi | `#6C4B7D` | rising steps |
| Technology & AI | Teknoloji | `#45588F` | matrix of cells, some lit |

**Type.** Two families, both self-hosted (OFL):

- *DM Serif Display* for headlines and the wordmark only. It is already the headline face of
  Mesut's cover images, so the site and the LinkedIn visuals read as one publication.
- *Schibsted Grotesk* for everything else: body, UI and figures. It was drawn for a news
  publisher, has tabular figures (`font-variant-numeric: tabular-nums` on all data), and
  covers Turkish.

Scale (fluid, 1.25 minor third at the body end, opening to ~1.5 at display sizes):
`--t-xs 13px · --t-s 15px · --t-m 17px (UI body) · --t-read 19-20px (article body) ·
--t-l 24px · --t-xl clamp(30-40px) · --t-xxl clamp(40-64px) · --t-hero clamp(44-104px)`.
Article measure is 66ch with line-height 1.7. Headlines use tight leading (1.02-1.1) and no
tracking games. Labels are sentence case. The design uses no uppercase eyebrows.

**Layout.** 12-column grid, max 1320px, 24px gutters, 20px page margin on phones.
Everything is left-aligned. Sections are separated by space and by a change of surface
(paper, night, paper), not by ornaments.

**Shape and depth.** Radius 2px on inputs and buttons only. Images are square-cornered,
except Mesut's portrait on the home page and in bylines, which is a circle.
The site uses no shadows and no glass. Depth comes from the night band and from image blocks.

**Motion.** `--ease: cubic-bezier(.2,.7,.1,1)`, durations 240-700ms. The site animates only
transform, opacity and stroke-dashoffset. `prefers-reduced-motion` shows the end state of
every chart with no animation.

## 2. Design style

- Mood: intelligent, analytical, calm, confident. A research note, not a pitch.
- The one bold thing: the headline typography, in navy serif at large size, set against
  the plain paper and the navy data band.
- Numbers are the imagery. The site uses no stock photography. The only photographs are
  Mesut's portrait and his own cover images.
- Covers never repeat the headline. Each shows the key figure, a small chart or a subject drawing on a navy, paper or
  deep topic-hue ground (`araclar/kapak.py`). Two neighbouring posts should not share a ground.
- Copy: Mesut's own words from the old site and his articles. The new interface text is
  plain and functional.

## 3. Scroll and visual effects (scrollcraft, applied with restraint)

Self-authored brief, from Mesut's written brief (no interview):

- Vibe: intelligent, analytical, confident, minimalist, international.
- Journey: who is writing (with his portrait) → this month's three figures → what he has
  written → a short data summary (the full data story is on `/veriler/`) → the six fields he covers → who he is → follow along.
- Feeling curve: orientation (calm) → curiosity (the data band opens) → **peak: "premiums
  grew 28%, then inflation took all of it back"** → focus (reading) → orientation (topics)
  → trust (about) → invitation (newsletter).
- It's the site where *the headline number gets deflated in front of you.*

| Beat | Device | Why |
|---|---|---|
| Hero | Static typographic set with his portrait and a one-row strip of this month's figures | The first screen states who he is, what he reads and where to start |
| Home data summary | Static version of the deflator chart, its result and the market tape | Keeps the articles within about one screen of the top |
| Data page, insurance | **Signature: sticky scrollytelling deflator.** Three steps (nominal growth, inflation, real growth). The bar chart re-draws at each step | The single engineered peak. The figures come from `veri/rakamlar.yml` and `veri/piyasa.yml`, and the calculation is shown |
| Data page, auto | 100-cell waffle that fills when it enters view | A different device. The electrified share becomes something you can count |
| Data page and home, markets | Live market tape with a status line | It separates live figures (FX, gold, BIST) from monthly releases |
| Featured analysis | Editorial lead story with two secondary stories and an index | Reading mode, with no motion |
| Topics | Six motif tiles. The motif draws on hover or focus | A different visual identity per topic |
| About | Two-column statement (the portrait is in the hero) | Trust |
| Newsletter | Inline form with an invitation | It closes the page instead of fading into the footer |

Article pages: a reading progress hairline at the top, charts that animate once when
scrolled into view, and nothing else that moves.

**Guardrails.** The site invents no statistics. Every figure carries its source and
period. Live and static data are labelled differently. Derived numbers (real growth,
non-life share) show their formula and a caveat when the periods differ.
