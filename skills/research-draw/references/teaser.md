# Teasers

A teaser is Figure 1: the picture above or beside the abstract. It makes a reader want the paper, and after ten seconds they can say **what was wrong and what this paper changes**. The full network belongs in the architecture figure.

**Before drawing, open both examples**: [one picture](../examples/teaser.png) and [a contrast](../examples/teaser_contrast.png). When web access is available, also open Figure 1 of three or more well-known recent papers on the topic, starting from the [published teasers](#published-teasers). Note what they give space to; do not copy a layout.

## 1. List what the paper sells

Write down, in the user's own words:
1. **The problem.** What goes wrong today, in a situation someone can picture?
2. **Each contribution** and the problem it answers. Two to four.
3. **The proof.** Results, measured numbers, real outputs that exist. Look for them in the project before planning around pictures you would have to invent.

Then write one sentence a stranger would understand: "One photo becomes a place you can look around", "A robot that imagines first does not knock the tower over". This sentence is the story. Every contribution must be visible as a part of it. **A name in a caption line or a list of keywords does not count as shown.**

## 2. Choose the kind

| The paper sells | Kind | What it looks like |
| --- | --- | --- |
| A result, task or dataset that impresses by itself | **One picture** | The result huge, its small input beside it, hardly any text |
| A better way of doing something: a new training signal, module, memory, strategy | **Contrast** | The usual way above, ours below, same input, different ending |

Most method papers need the contrast. If the pictures alone would leave a reader asking "but what did you do?", choose it. If two kinds fit, draw the stronger one and describe the other to the user in a sentence.

### One picture

Pick the shape: a striking result with its input; a hard scene with the right answer marked on it; the same input with an earlier failure and your result; a grid of varied uses; one subject changing along time or scale; a surprising observation. If the finding is about behaviour and has no output to look at, a physical metaphor works, such as a text as a tape that stays anchored or tangles. It must match the finding part by part.

- Pictures fill about 70% of the area and one is clearly the largest.
- No module boxes. At most three arrows; connect with position, matching frame colours, outlines and view cones.
- Under about 25 words, 28 px or larger on an 1800 canvas.
- Objects stand free, without cards or grey panels.

### Contrast

- **Two rows, same columns, same input.** Columns follow the story, for example *training → model → real use*, or *it sees → it decides → what happens*. Only what the paper changes differs between the rows, so the eye finds it at once. The ending of each row is a picture; for text or a score, see below.
- **Each contribution is one visible difference**, in the column where it acts. Show what it *does*, not its box: a memory whose old entries fade next to one that keeps them, a closed box next to a glass one with gears, a thick arrow from the input the model relies on. A plain block with the model's name may stand between them.
- **Give each part one short phrase** saying what happens: "old entries fade", "the state is shaken in training". Put the paper's own name for it in bold.
- **Two or three differences carry the story.** A further contribution joins only if it has a natural place in a column. Otherwise leave it to the caption and tell the user, instead of squeezing in a corner.
- **A contribution about another situation** (long tasks, other data, speed) gets one strip below or one panel beside the rows. One, not a dashboard. Measured results fit there: a few bars with their numbers beside a real output.
- **When the output is text**, the two endings can look alike. Set the answer large, colour the words that decide it, and put the difference beside it as a mark or picture: the source it rests on, the wrong word struck out, the step it skipped. If both answers are equally good, let the middle column and the measured numbers make the point.
- About 40 to 60 words of your own, not counting example text, axis names and numbers. Example text stays short: one or two lines each. Story words 26 px or larger, nothing under 24. Neutral grey for the usual way, one accent colour for ours, everywhere. Red only for failure.
- **Not this:** an overview pipeline with a zoom panel per module, followed by results. Each panel may be right, yet nobody sees the problem and there is no story. It is an architecture figure with a results table.

## 3. Be fair

A contrast makes a claim about other people's work, so it needs more care than any other figure.
- **Name the usual way, and check that it matches.** A specific earlier method that really has the parts you replace is best, with its own measured numbers. If the row stands for a group, say which.
- **Show a rival's failure only from its real output.** Open the outputs first. If they look as good as ours, let the measured numbers and the difference in mechanism carry the comparison, and do not draw a failure.
- **Do not exaggerate the usual way.** Fading is not vanishing. Give both rows the same events.
- **Numbers**: only measured ones, with the setting in the caption. Tell the user where the paper is *not* ahead, how small a lead is, and whether other differences, such as training data, could explain it.
- **Schematic or real?** Say which parts are real data and which illustrate. Line widths that suggest attention or importance are schematic unless measured. An overlay from a reference signal must not pass for the model's output.
- **When a real overlay does not line up, stop and find out why.** It is often a bug in the data, and the user needs to know.
- No results yet: show the task and the intended behaviour, and say it is illustrative. Write no numbers that read as performance.

## 4. Get the pictures

Pictures decide the quality, so spend the effort here.
1. Real inputs and outputs from the project: images, spectrograms, text, saved model internals. Prefer a typical example over the best one, and say how it was chosen.
2. For a physical subject without real images, a rendered scene: [3D scenes](scene.md). Abstract ideas can become objects too: a judge, a street with noise, a memory as shelves. Use the same objects and camera in both rows.
   If the user prefers no 3D, or the figure prints very small, draw a **flat illustration**: each object once as a small SVG with one dark outline weight and two or three flat colours, then place, turn and overlap those objects everywhere. `render.py drawing.svg` turns each into a PNG with a transparent background for `image()` or `node(img=...)`.
3. For text, the actual example, typeset large, with the decisive words coloured.

Section 3 of [paper figures](figure.md) applies to type, colour and outlines. Usual canvas: 1800 wide, 600 to 1100 high. For one column, about 900 wide with a single picture.

## 5. Build and look

Build with figlib as in section 5 of [paper figures](figure.md). In a contrast, draw both rows with one function, so they stay aligned: see [the script](../examples/teaser_contrast.py).

Then look at the PNG:
1. **Tell it back.** Looking only at the figure, say what was wrong, what is new and what it gives. Compare with the list from step 1. A contribution you cannot point at is missing.
2. **Small.** At 600 px wide, is the story still clear and the main picture still first?
3. **Cover all text.** Do the pictures still show which side does better, or what became possible?
4. **Is it an architecture figure in disguise, or a dashboard?** Many boxes with module names, or four panels of equal weight: go back to step 2.
5. **Is it fair?** Go through section 3 once more against the source.
6. Are marks, counts and labels right, and is any text on top of a picture's edge? Do SVG and draw.io agree?

When the teaser uses manuscript terms, [check its labels](labels.md) against the same vocabulary as the method figure.

## 6. Deliver

SVG, .drawio, PNG and the scripts. Give the one-sentence story, what is real and what is illustrative, the limits a reviewer would raise, and a caption that starts with the story. If the user says it is only so-so, change the story or the kind, not the spacing.

For an idea that is still open, do not put numbered markers on the teaser. Keep them on the method sketch, and discuss the teaser by its message: is this what you want people to remember?

## Published teasers

Open Figure 1 of each. The figures belong to their authors, so link to them rather than copying them.

One picture:
- [VGGT](https://arxiv.org/abs/2503.11651) and [TRELLIS](https://arxiv.org/abs/2412.01506): results fill the figure
- [Depth Anything V2](https://arxiv.org/abs/2406.09414): same inputs against earlier methods, then one strip of numbers
- [CountGD](https://arxiv.org/abs/2407.04619): answers written on the images

Method in the story:
- [CoT-VLA](https://arxiv.org/abs/2503.22020): the usual model above, theirs below, then a real run
- [TraceVLA](https://arxiv.org/abs/2412.10345): the one changed input shown as a picture
- [SAM 2](https://arxiv.org/abs/2408.00714): task, model and data side by side
- [CRAG](https://arxiv.org/abs/2401.15884) and [Adaptive-RAG](https://arxiv.org/abs/2403.14403): language methods, told with a real question and its passages
- [RDT-1B](https://arxiv.org/abs/2410.07864): model and scores above, what it can do below
