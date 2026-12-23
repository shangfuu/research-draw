# Research Draw

An agent skill that draws **method figures in the style of recent top-conference papers**, and turns **a rough idea into a picture you can discuss**. Every figure comes as an SVG with native text and a `.drawio` file you can edit.

https://github.com/user-attachments/assets/4ca9c469-489f-4a4d-b9f9-dccf6532d07b

![A method figure: one photo of a lighthouse island goes through an encoder and a transformer, becomes a cloud of 3D Gaussians and is seen from three new cameras](skills/research-draw/examples/figure.png)

| Start with | Ask your agent | You get |
| --- | --- | --- |
| A paper, method section or model code | “Draw the main architecture figure for this paper. I want to edit it in draw.io.” | A finished figure checked against the source |
| An idea in a few sentences | “Here is my idea. Sketch it so I can discuss it with my advisor.” | A draft figure and a page of numbered points to discuss |

[Install](#install) · [Draw a paper figure](#draw-a-paper-figure) · [Discuss an idea](#discuss-an-idea) · [Requirements](#requirements)

## Install

Choose one method.

**Claude Code** — enter these commands one at a time in chat.

```text
/plugin marketplace add shangfuu/research-draw
/plugin install research-draw@research-draw
```

**Codex** — run these commands in a terminal.

```bash
codex plugin marketplace add shangfuu/research-draw
codex plugin add research-draw@research-draw
```

**Skills CLI** — run from the project where you want to use it. Add `-g` for all your projects.

```bash
npx skills add shangfuu/research-draw --skill research-draw
```

**By hand** — clone the repository and link the skill, so that `git pull` updates it.

```bash
git clone https://github.com/shangfuu/research-draw.git
ln -s "$PWD/research-draw/skills/research-draw" ~/.claude/skills/research-draw
```

## Draw a paper figure

```text
Draw the main architecture figure for this Overleaf project.
Use the notation from the method section and show the new module in detail.
```

The agent lists the terms and layers named in the source, draws one continuous flow, renders both formats and checks every arrow against the text. It tells you what it simplified and what it inferred. Check that list before you submit.

The style rules are in the [paper figure guide](skills/research-draw/references/figure.md). It links to published figures for comparison.

## Discuss an idea

```text
My idea: before a robot moves, let it imagine a few possible futures
and only act on one that ends well.
Sketch it so I can discuss it with my advisor.
```

![An idea sketch: a robot imagines three futures and acts on the one where the tower stands. Dashed, numbered parts are still undecided](skills/research-draw/examples/idea.png)

Solid parts are in the original idea. Dashed parts with a number still need a decision, or use a detail the agent filled in.

You also get `idea.html`, a local page with the figure and one entry per number. Pick an option or write a comment, press **Copy reply** and paste the text into the chat. The agent draws the next version and keeps the old one. When everything important is settled, ask for the paper figure.

The page makes no network requests, and your answers stay in your browser. It is available in English and Traditional Chinese. See the [idea sketch guide](skills/research-draw/references/idea.md).

## Requirements

- **Drawing**: Python 3 with Pillow.
- **Checking the render**: Chrome, Chromium or Edge for the SVG and the [draw.io desktop app](https://www.drawio.com/) for the `.drawio` file. The agent reports a format it could not check.

Run `python3 -m unittest discover -s tests` from the repository root to test a local checkout.

## About the examples

Both methods are made up. Their pictures are rendered from [one Blender script](skills/research-draw/examples/art.py), and the finished images are included, so you do not need Blender.

## License

Copyright © 2026 [shangfuu](https://github.com/shangfuu). Available under the [MIT License](LICENSE). The linked papers and their figures belong to their authors.
