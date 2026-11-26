# Template contract for IT Helpdesk project proposal

## Reference

- Retained reference: `F:\Dowload\PROJECT_PROPOSAL.docx`
- SHA-256: `E0DB5497E20F12E8D46D9FDF100C4BCCB3943AED350063CB76458D2813B6EB11`
- Reference size: 204616 bytes
- Page count: 4 pages from Microsoft Word PDF export
- Section count: 1
- Visual evidence: `template-reference-render/page-1.png` through `page-4.png`
- Structure evidence: `template_inventory.json`, `template_layout_details.json`, `template-style-evidence.json`

## Page system

- ISO A4 portrait, 8.27 by 11.69 inches.
- One continuous section beginning with a new-page section start.
- Margins: top 0.69 in, bottom 0.69 in, left 0.76 in, right 0.76 in.
- Header distance 0.49 in and footer distance 0.49 in.
- Single column. No distinct first-page header/footer, no odd/even variation.
- Header and footer contain no visible content. No page-number fields.
- Content flows naturally over four pages. The 8-row sprint table splits between pages 3 and 4 with its header row repeated.

## Typography

- Body: Times New Roman, 11 pt, black, left aligned, single line spacing.
- Main title source pattern: centered, bold, 17 pt, 3 pt after. Final document must use Word `Title` style and black text per document rules while preserving the centered title footprint.
- Subtitle: centered, italic, 11 pt, black, 15 pt after.
- Heading 1: Times New Roman, 14 pt, bold, 15 pt before, 7.5 pt after, keep with next. Source uses blue; final keeps the reference hierarchy but uses black headings to meet document output rules.
- Heading 2: Times New Roman, 12 pt, bold, 7.5 pt before, 5 pt after, keep with next.
- Labels such as `Tên đề tài`, `Nhóm sinh viên`, and `Giảng viên hướng dẫn` use bold 11 pt lead-ins followed by regular 11 pt values.
- The sprint-plan lead sentence is italic 11 pt.
- Avoid direct font-size reduction to fit content. Shorten content or rebalance paragraphs first.

## Lists

- Standard bullet: numbering ID 1, level 0, left indent 420 twips, hanging 260 twips, 0 pt before, 3 pt after, 12 pt line height.
- General-information bullet: numbering IDs 2 or 3, level 0, left indent 720 twips, hanging 360 twips.
- Nested member list: numbering ID 4, level 1, left indent 1440 twips, hanging 360 twips.
- Nested solution-role bullets: numbering ID 1, level 1, left indent 840 twips, hanging 260 twips.
- Preserve numbering definitions and paragraph numbering properties from the reference package.

## Tables

- All tables use fixed layout, Times New Roman 10 to 11 pt, thin black grid borders, and 3 pt top/bottom plus 4 pt left/right cell padding.
- Header rows use fill `#2E74B5`, bold white text, and repeat on page breaks where needed.
- Stakeholder table: 4 rows by 3 columns, total width 8600 twips; grid 2000, 3300, 3300 twips.
- Technology table: 14 rows by 2 columns, total width 10000 twips; grid 4600, 5400 twips.
- Sprint table: 9 rows by 4 columns, total width 9000 twips; grid 1050, 750, 2900, 4300 twips.
- Body rows have white fill. Text wraps naturally; no fixed row heights. Narrative columns align left and short labels align left as in the source.

## Components

- Centered two-line title block on page 1.
- Eleven numbered Heading 1 sections and two Heading 2 scope subsections.
- Three structured tables: stakeholders, technology stack, and eight-sprint plan.
- No images, captions, footnotes, endnotes, comments, tracked changes, content controls, hyperlinks, or fields.
- No headers, footers, decorative rules, callouts, or watermarks.

## Content flow

1. General information: project title, editable student/member entries, editable supervisor entry.
2. Problem statement: current pain points and proposed solution.
3. Stakeholders: three roles summarized in a compact matrix.
4. Objectives: three measurable system outcomes.
5. Scope: in-scope and out-of-scope bullet lists.
6. Solution overview: web form and role capabilities.
7. Proposed architecture: architecture choice and responsibilities of layers/components.
8. Technology stack: two-column implementation matrix.
9. Core features: concise bullet inventory.
10. Development plan: one sentence plus an eight-sprint, 16-week table.
11. Expected results: working-system outcomes followed by project artifacts.

## Slot map

- `word/document.xml`, body paragraphs 0-1: rewrite title and subtitle.
- Body paragraphs 2-16: rewrite general information and problem statement while preserving list levels and spacing.
- Body paragraph 17 and table 0: keep section heading, rewrite all stakeholder header/body cells.
- Body paragraphs 18-24: rewrite objectives; paragraphs 23-24 remain empty spacer slots.
- Body paragraphs 25-39: rewrite scope headings and bullets, preserving eight in-scope and four out-of-scope slots.
- Body paragraphs 40-46: rewrite solution overview and three nested role slots.
- Body paragraphs 47-53: rewrite architecture selection, description, and four layer bullets.
- Body paragraphs 54-63: preserve empty flow slots that position the technology section; do not insert content.
- Body paragraph 64 and table 1: rewrite technology section and all cells while retaining 14 rows.
- Body paragraphs 65-74: rewrite core-features heading and nine bullet slots.
- Body paragraphs 75-76 and table 2: rewrite plan heading, italic lead, and all sprint cells while retaining eight sprints.
- Body paragraphs 77-84: rewrite expected-results heading, lead-ins, five bullets, and preserve list formatting.
- Personal names, student IDs, and supervisor are unavailable. Fill these source slots with explicit editable placeholders rather than sample identities.

## Package preservation

- Full part inventory with size and SHA-256 is recorded in `template_inventory.json`.
- Preserve `[Content_Types].xml`, package relationships, theme, styles, numbering, settings, font table, core/app properties, and all relationship IDs unless a verified required edit applies.
- `word/document.xml` is the only planned content-edit part. Title style application may change its paragraph style reference.
- The package contains no media, headers, footers, comments, footnotes, endnotes, fields, or content controls.
- The reference file must remain byte-for-byte unchanged at the recorded hash.

## Fidelity gates

- Final remains A4 portrait with the same margins, one section, no headers/footers, and recognizable four-page proposal composition.
- All eleven sections appear in the same order, with the same three table types and the same list hierarchy.
- Tables retain their fixed grids, header fills, padding, borders, and repeat behavior.
- Every final page must be rendered and inspected at 100 percent. No clipping, overlap, split heading, isolated header row, broken bullet, or excessive blank area is acceptable.
- Re-run section, style, heading, image, field, footnote, and content-control audits after authoring.
- Compare final and reference package inventories. Changes outside `word/document.xml` and unavoidable metadata updates require explanation and review.
