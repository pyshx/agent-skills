# Evaluate work on long documents, PDFs, and images

Use this when the input is large or isn't plain text. The main habit is to separate mistakes in reading the input from mistakes in reasoning about it.

## Long documents

Accuracy falls as input grows, well before the context window is full. The test depends on the output:

| Output | Example | What to do |
|---|---|---|
| Stays the same size however long the input is | Find the liability cap in a contract | Put the fact at the start, middle, and end of inputs of different lengths, and look for a drop in the middle |
| Grows with the input | List every obligation in the contract | Split, process each part, and combine. Find the largest part size that stays reliable |

Starting sizes: 2,000 to 4,000 tokens for simple extraction, and about three to five ideas per part for harder work.

**Judges have the same weakness.** Show the judge only the source passage that matters. If you can't, judge part by part and combine the verdicts.

## PDFs

Getting text out of the PDF is often the largest source of error: OCR mistakes on scans, broken tables, columns read in the wrong order.

- **Record the kind of PDF.** Digital files extract cleanly. Scans are noisy. Report results for each.
- **Evaluate extraction first, by itself.**
- **Judge the model on the text it received, not on the original page.** If OCR read 1,800 as 1,300, a model that answers 1,300 did its job. Comparing with the PDF blames the wrong part.
- **Test the layout you pass on.** The same table laid out by row or by column can give different answers.
- **Consider sending page images** to a vision model when layout carries meaning. That removes OCR errors and adds errors of visual interpretation, so evaluate those.

## Images

Look for four kinds of error:

- position and spatial relation ("the label left of the barcode");
- counting;
- reading text in the image;
- objects or details that aren't there.

Labellers need the image in front of them. An automated judge has to be a vision model that is good enough to see what they see.

For **generated images**, check the whole composition against the request: the right number of things, the right identities, the right arrangement. Use careful human review or a vision model. Structured prompts help the generator.
