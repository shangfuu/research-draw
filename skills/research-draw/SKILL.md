---
name: research-draw
description: Draw publication-quality architecture, pipeline and method figures in the visual style of recent top-conference papers (CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, ACL, EMNLP, Interspeech) as SVG plus editable draw.io, design teasers (Figure 1) that show why the work matters, as one striking picture or as the usual way against the new way, and turn a rough research idea described in a prompt into a picture people can discuss. Use whenever the user wants a model diagram, framework or overview figure, "Figure 1", "Figure 2", a teaser, 前導圖, 架構圖, 方法圖, 流程圖 for a paper, wants to visualise a network from code or paper text, wants a diagram to look more like a top conference or less AI-generated, or asks for a drawio version. Also use when the user describes a method idea and wants to see it, sketch it, compare variants or talk it through with an advisor or coauthor, 把想法畫出來, 想法可視化, 討論用的圖, even if they do not say "figure". Not for data charts or result plots.
---

# Research Draw

Pick the job from what the user has, then read its guide in full before drawing.

| The user has | Guide | Result |
| --- | --- | --- |
| A paper, method text or code | [Paper figures](references/figure.md) | A finished figure that matches the source |
| A paper or idea, and wants the first picture people see | [Teasers](references/teaser.md) | A first figure that shows why the work matters: one striking picture, or the usual way against the new way |
| An idea, a few sentences, a whiteboard thought | [Idea sketches](references/idea.md) | A draft picture plus a page of numbered points to discuss |

The difference is what counts as true. A paper figure may show only what the source says. An idea sketch has to fill gaps to be drawable at all, so it shows which parts are the user's and which are filled in. If the source is a draft with some parts undecided, draw it as an idea sketch.

An idea sketch grows into a paper figure. When the open points are settled, keep the same script, remove the markers and continue with the paper guide.

A teaser and an architecture figure answer different questions: why care, and how it works. A teaser may show the one idea that changed, never the whole network. When the user asks for both, follow each guide separately and do not simplify one into the other.

For every paper-backed drawing and revision, use the [paper label check](references/labels.md). Keep module names, notation and the identity of expanded stages consistent with the manuscript across figures.

All jobs draw with [figlib](scripts/figlib.py), which writes an SVG with native text and an editable .drawio file from one Python script. Python 3 with Pillow is required. Match the language of labels to the user's paper or request.

If the figure needs a picture of a physical scene, such as objects from several views, a robot or a crowded table, and no real image exists, read [3D scenes](references/scene.md). It uses Blender when it is installed and is optional.

Unpublished ideas and drafts are private. Work in local files, and do not upload them or put their details in web searches unless the user asks.
