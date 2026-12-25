# Paper names and notation

## Read the paper before drawing

Build one local `paper-labels.json` per manuscript, shared by the overview, details, teaser and revisions. The agent prepares it and fills in `terms` before writing any drawing code. A vocabulary copied from a finished figure repeats its mistakes and then passes. Read the definitions, equations, LaTeX macros and architecture table. Record each full name and acronym exactly, including case, hyphens and spelling. If space is short, use the paper's acronym alone. Never invent an expansion or silently substitute a code identifier. For a PDF, use a local verified transcription of the relevant text and equations.

Scope symbols by meaning. Check case, Greek letters, hats, primes, indices, subscripts, superscripts, transpose versus Hermitian transpose, operands, operator order, dimensions and loss weights. Keep the learned factor, auxiliary prediction and target distinct. A shortened equation must still be true. Prefer a named operation if an exact expression will not fit. Use source-defined symbols in labels, legends, connectors and captions.

## Check where a module belongs

List each stage in execution order with its input, operations, output, scale, heads and external edges. Mark the instance opened in the figure. Opening replaces that occurrence in place. Label the parent stage and block, including any sampling outside the open box. Keep that instance fixed during reflow unless the user requests a different one. If moving detail to another figure, retain the subject's name inside its parent and reconnect every port to its real source. Collapse the expansion and check the list again. A shared block design does not imply shared weights. Resolve conflicting stage counts against implementation if available, otherwise disclose the ambiguity.

## Run the check twice

Here `S` is the skill scripts directory. Before drawing, run [check_labels.py](../scripts/check_labels.py) without a figure to compare `terms` with the paper. Fix every issue first.

```sh
python3 "$S/check_labels.py" --paper paper-labels.json
```

After saving, add the expected labels under `figures` and compare both exports. Supply a figlib stem without the extension.

```sh
python3 "$S/check_labels.py" overview --list
python3 "$S/check_labels.py" overview --paper paper-labels.json
```

Example for two text nodes in a figure whose definitions appear in `method.tex`:

```json
{
  "terms": {
    "attention": {"text": "Example Gated Mixing Attention", "source": "method.tex"},
    "abbr": {"text": "EGMA", "source": "method.tex"},
    "aux": {"text": "L_{pred}", "tex": "L_{\\text{pred}}", "source": "method.tex"}
  },
  "figures": {
    "overview": {
      "attention-t": "[[abbr]] · [[attention]]",
      "map": "Auxiliary map [[aux]]"
    },
    "detail": {"title": "[[abbr]]", "output": "[[aux]]"}
  }
}
```

Use the stem basename and figlib node IDs. Keep distinct basenames for variants. Set expected labels independently from the paper. Use the listing to locate IDs and review coverage, never to auto-approve generated text. Reference terms with `[[key]]` for all paper names and notation. Literal labels are for reviewed connective prose and standard operations. An acronym from the paper written as literal text fails. A full name or symbol written that way is not detected, so reference the expansion beside an acronym too. Use figlib's visible script notation, e.g. `x̂^{A}_{i}`, without styling markup. Paths are relative to the JSON. By default each term must occur verbatim in its source. Use `tex` for the exact source fragment when converting notation to display text. Verify the conversion by eye.

The check fails for stale source fragments, missing or unreviewed IDs, changed labels, or different labels on corresponding nodes in native figlib SVG and uncompressed draw.io. Legacy SVG without node IDs allows only a whole-figure comparison of line counts and contents. It ignores whitespace wrapping and font styling. Inspect bold vectors, calligraphic fonts, rendered accents, label placement, embedded images and stage wiring separately. A passing check verifies the reviewed mapping only. Never change the mapping merely to silence a mismatch. If no paper exists, identify unverified terminology instead of claiming a paper check.
