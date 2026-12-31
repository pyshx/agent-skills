---
name: notion-writing
description: Write or restructure a Notion page that other people will read, such as a report, proposal, design doc, investigation, or project page. Covers the prose, the page layout, native Notion charts, and small interactive HTML blocks placed next to the text they explain. Use before creating a Notion page, before rewriting one, and when a page needs a chart, a diagram, or something the reader can operate. Requires Notion MCP tools.
---

# Notion writing

The text carries the page. Add a chart or an HTML block only where it answers a question that the text can't answer as well.

A ticket, a status update, or a short note needs only the "Write the text" section.

## Write the text

- Use `shared-doc-writing` to choose the reader and the main point, and to put the conclusion first.
- Edit the prose with `technical-writing` and `unslop` when they are installed.
- When you edit an existing page, fetch it first. Match its style, and change only what the task needs.

Read `notion://docs/notion-flavored-markdown-spec` with the Notion fetch tool before you write page content. It has the current syntax for every block, so this skill does not repeat it.

## Choose the block

Take the first row that fits.

| The reader needs to | Use |
|---|---|
| Read an argument, or one or two numbers | Text |
| Look up exact values | A table |
| Compare amounts, or see a trend or a share | A native chart |
| Follow a fixed flow or structure | A Mermaid code block |
| Change an input, step through states, or see a form that Notion lacks | An HTML block |

Don't rebuild a native chart in HTML. Readers can filter a native chart and correct its rows, but they can't edit an HTML block.

## Put each block beside its text

- Split the interactive parts. Make one small HTML block for each question, and place it in the section that raises the question. Don't put the whole report in one HTML block, and don't collect the blocks at the end.
- Put a block and a short explanation side by side in `<columns>`. Give the block the wider column. Use the full width when labels don't fit, or when the explanation is longer than the block.
- State the finding in the text. Notion search, comments, and exports may not reach what is inside the block.
- Give each block a caption that says what it shows.

## Add a native chart

A Notion chart is a view of a database. Read `notion://docs/view-dsl-spec` for the chart settings.

1. Reuse the database that holds the data. If there is none, create one under the page, with one row for each data point and the source of the numbers.
2. Choose the form: `column` or `bar` to compare, `line` for change over time, `donut` for a few parts of a whole, `number` for one total.
3. Create the view with `type: "chart"` and `parent_page_id`. Name the view after what it measures, with the unit. Notion adds the chart at the end of the page.
4. Fetch the page. Move the chart's `<database>` tag to its place with `update_content`. Keep the tag's URLs unchanged, and move only the tag. Text added in the same edit can land somewhere else on the page.
5. Fetch the page again, and check the order of the blocks.

## Add an HTML block

1. Build the block with the installed HTML skill that fits: `html-diagram` for relationships, states, and quantities, `html-prototype` for a working screen, or `html-wireframe` for a rough layout.
2. Fit it to Notion:
	- One self-contained file under 200 KiB, with no external scripts, fonts, or requests.
	- A layout that works from about 300 px wide, with a transparent background.
	- Light and dark colors through `prefers-color-scheme`.
	- Content about 440 px tall. The frame does not shrink to fit short content.
	- Labeled controls that work from the keyboard, and a useful first state before anyone touches them.
3. Upload it with `create_attachment` and a filename that ends in `.html`. Readers see the filename, so make it descriptive.
4. Place the returned `<embed>` tag. The upload expires after one hour if no page uses it. Never paste the HTML into a code block.

Everyone who can open the page can read the block's source. Leave out secrets, personal data, and client data that the page itself may not show.

## Check the page

Fetch the finished page. Confirm that every block is in its section, and that no placeholder is left. If a browser with access is available, open the page and operate each HTML block once. If not, tell the user that you did not see the page rendered.
