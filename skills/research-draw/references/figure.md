# Paper figures

Use this for a method, architecture or pipeline figure that belongs in a paper. For an idea that is still being shaped, start with [idea sketches](idea.md).

The target: a reader grasps the whole method in ten seconds, then finds a few well-chosen details where the new idea is. Overview first, some detail, nothing else.

**Before drawing, open [the example](../examples/figure.png)** and, when web access is available, two or three main figures from the [published references](#published-references) closest to the topic. They calibrate the look better than any rule here. Learn how they draw. Do not copy one paper's layout or artwork.

## 1. Facts and message

Read the source of truth: code and config if they exist, otherwise the method text. Note the order of operations, what is shared, frozen or training-only, and where losses attach. List every term of the key equations (weights, residuals, counts such as *K*) and every layer the text names for each new module; this list is checked again in step 6. If the source leaves wiring ambiguous, draw it neutrally and tell the user.

Before drawing, build the [paper vocabulary and stage list](labels.md) and run its vocabulary check. Do not start the drawing script until it passes. Use the manuscript for published names and notation even if implementation identifiers differ. Flag conflicts between the text, table and code.

Then write down:
- **The problem and the message**, one sentence each. What goes in, what comes out, what is new?
- **The one place that deserves detail.** Everything else is a single named block.
- **What to drop.** A figure that shows everything explains nothing. Inner structure of standard modules, normalisation, loss weights and formulas belong in the caption, the text or a separate figure.

## 2. Composition: one picture

- **One continuous flow** the eye can follow from input to output, drawn as a single scene. Put the detail inside the flow, at the spot where it happens, by drawing that module larger and opened up. Do not build a row of zoom-in sub-panels under an overview; it splits attention and reads like documentation. If a second module truly needs opening, suggest a second figure.
- **Let the method choose the shape.** Flows may turn, go upward, fork, loop. Bottom-to-top suits transformers and routing; left-to-right suits image and audio pipelines; side by side suits "old vs ours". A uniform left-to-right grid of equal boxes is the default to avoid.
- **Concrete example first.** A real photo, spectrogram, question or prompt at the input, and what the method does to it at the output. For language methods, show actual text with the important words coloured, and the number that matters (say, tokens before and after). This is how a reader sees the problem, not just the plumbing.
- **Give the result room.** If the method makes or changes something people can look at, draw that thing largest and let it show the change itself, such as points turning into a finished scene. Use a real result when there is one. Without one, render a simple scene instead of drawing flat clip art if Blender is available ([3D scenes](scene.md)), and tell the user it is illustrative.
- **Label the example by role.** If the input has parts, name each part. Colour the words that matter in the input and reuse that colour where they reappear in the output, such as the mask they produce.
- **If the idea arrives in steps, show the steps**: (a) → (b) → (c), each adding one change, with arrows between them. Do not skip the intermediate stage.
- **Overview does not mean empty boxes.** A module the paper itself designs shows one level of inside, drawn compactly within its own block (a few touching layer bars, tokens going in and out). Go down to the level the text itself names: if it lists a module's layers or steps, draw those, not a summary label you invented, because readers compare the figure with the text. The same kind of part keeps one colour across all modules. Only standard, unchanged modules stay blank. Losses are complete: each one named, joined to the prediction and the target it compares.
- **Uneven weight.** Hero large, supporting blocks small, main path heavy, side paths light.

Canvas: 1800 px wide for two columns, usually 480 to 760 high. About 900 wide for one column.

## 3. Drawing language

What makes a diagram look machine-made is mostly *web-page styling*: pastel cards with same-colour borders and top-left headings, thin grey arrows, small grey text floating in roomy boxes, everything flat, equally sized and on a grid. Published figures look different:

- **Outlines and arrows are near-black.** Fills carry the colour, borders do not. (figlib defaults.) Colour an arrow only when it marks a special path, then make it vivid (RED, BLUE, GREEN) and use it for that path alone.
- **Big labels that fill their box.** 26 to 32 px on an 1800 canvas, bold for module names, 22 px as the floor. Size the box to the label with roughly 10 to 16 px around it, not the other way round. Text is black; no grey helper text.
- **Containers are part of the drawing.** Frames are welcome: a solid light-grey or tinted area without border, a dark thin outline, or a dashed outline. The title is centred on top (inside or above). Mix looks by role; two containers are plenty.
- **Things look like things.** Feature maps are lying slabs or cubes, spectrograms are tilted sheets, sequences are rows of squares, scores are small bars, frozen and trainable are snowflake and flame, input/output hand-offs may be block arrows. Use two or three of these where they mean something.
- **Plain rectangles are the default for modules, encoders and decoders included**, with slightly rounded corners; keep sharp corners for data cells and touching layer bars. A trapezoid is for when changing resolution is the point; several in one figure look like a template.
- **Use the paper's notation.** Data and modules carry the symbols of the text (*x*_{img}, *F*_{enc}, *h*_{seg}), so reader and equations meet. Name plus symbol is ideal.
- **Say what each box is.** Every block carries a word for what it is; a bare symbol is not enough for an intermediate result. If colour adds a second meaning, such as what a part stores or specialises in, keep it when it carries the paper's argument, but label the box as the object and explain the colour in the legend. Inputs are what the module really receives, not a stand-in from elsewhere in the system.
- **Show symbol and value together** when the figure uses concrete counts (a symbolic formula next to its value), and make the number of drawn arrows match.
- **Link outputs to the picture.** When outputs refer to places in an image, draw them as coloured cells with a curve from each to its own box or region.
- **Repeat once, write ×N.** Never draw four identical blocks for a stack of four. For parallel copies, two and an ellipsis suffice.
- **Add-ons are drawn beside their host**, same height or attached along an edge, with a "+" if they are summed. A small chip floating inside a big box looks like a sticker.
- **Different directions of flow get different vivid colours** where they interleave, such as top-down and bottom-up fusion.
- **Layers of one module can touch** or sit 4 to 8 px apart without arrows between them; adjacency already says "then".
- **Curves and diagonals** are right for fan-out, routing and attention. Pipelines stay orthogonal with square corners.
- **Colour by role**, 3 to 5 clear hues, the same hue for the same thing everywhere.
- Serif type (Times), italic maths symbols, names written on the blocks. Anything coded by colour, icon, line style or small symbol and not labelled in place gets an entry in one compact legend in an empty corner; small helper operators can show their contents there too. If everything is labelled in place, no legend.

## 4. Lines

Sloppy wiring is what readers notice first.
- Every arrow starts on the thing that produces the data and ends on the thing that uses it. Nothing floats, nothing stops at a panel border when it means a block inside.
- Every arrow carries something you can name (a feature, a score, a token). If you cannot name it, or a reader could ask "what is this giving?", label it or reroute it. A helper model used by several steps sits next to them, with what goes in and what comes out both visible.
- Parts that act together are visibly joined: an adapter attached to its layer, a memory joined to its reader.
- Main path straight. figlib levels simple arrows for you; for tall or unequal boxes give an absolute port, `("l", y)`.
- No crossings if any rearrangement avoids them. Move blocks before adding bends; more than two bends means the layout is wrong.
- Visible shaft of at least 25 px, equal gaps along a row.

## 5. Build

Write one Python script that imports [figlib](../scripts/figlib.py). The docstring at its top lists every shape. Install Pillow if it is missing. Positions come from a few variables (row centres, column starts). [The example script](../examples/figure.py) shows the idiom. In the commands below, S is this skill's scripts directory.

```
PYTHONPATH="$S" python3 my_figure.py
python3 "$S/render.py" figure
```

`save()` prints SMALL, CLIP, TIGHT, LOOSE, OVERLAP, NEAR, COVER, CROSS, XEDGE and SHORT warnings. Fix them or accept a deliberate one with `allow=[...]`.

The renderer needs Chrome, Chromium or Edge for the SVG and the draw.io desktop app for the .drawio file. It names a missing tool. Report a format you could not render as unchecked.

## 6. Look, and be hard on it

Open the PNG next to the figures you used for calibration:
1. Would it pass unnoticed among them? Name the thing that gives it away, and change it.
2. Cover the labels: is it still clear where the flow goes and what matters?
3. Read it as someone who has not read the paper. What is the problem, what is new? If that takes more than ten seconds, remove things.
4. Trace every arrow against the facts. Does each start, end and mean something? Then tick off the list from step 1: every equation term and named layer is drawn or deliberately left to the caption, and drawn counts are right.
5. Is any text cramped, tiny, or lost in a big box? Any dead area?
6. Collapse each expanded block back into its named stage. Compare the resulting stage sequence, counts, skip sources and auxiliary paths with step 1. Recheck after reflow or separation.
7. Run [the label check](labels.md) on each final SVG/draw.io pair. Inspect mathematical typography in both renders. Resolve mismatches or state the exact outstanding labels and source conflict.

Expect three or four rounds; the first draft is usually too detailed.

## 7. Deliver

SVG, .drawio, PNG preview, the script and the reviewed paper vocabulary for later revisions. Say what was simplified (for the caption), what is inferred, and which images are real outputs and which are illustrative. Keep earlier versions.

## Published references

Open the main method figure of each paper. The figures belong to their authors, so link to them rather than copying them into a project.

- [VGGT](https://arxiv.org/abs/2503.11651) and [DUSt3R](https://arxiv.org/abs/2312.14132) for tokens, transformers and geometry outputs
- [Depth Anything](https://arxiv.org/abs/2401.10891) for labeled and unlabeled training paths
- [YOLO-World](https://arxiv.org/abs/2401.17270) and [Grounding DINO](https://arxiv.org/abs/2303.05499) for image and text fusion
- [SeeSR](https://arxiv.org/abs/2311.16518) and [MambaIRv2](https://arxiv.org/abs/2411.15269) for restoration networks
- [LightenDiffusion](https://arxiv.org/abs/2407.08939) and [GLARE](https://arxiv.org/abs/2407.12431) for multi-stage enhancement
