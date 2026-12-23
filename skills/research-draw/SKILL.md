---
name: research-draw
description: Draw publication-quality architecture, pipeline and method figures in the visual style of recent top-conference papers (CVPR, ICCV, ECCV, NeurIPS, ICML, ICLR, ACL, EMNLP, Interspeech) as SVG plus editable draw.io, and turn a rough research idea described in a prompt into a picture people can discuss. Use whenever the user wants a model diagram, framework or overview figure, "Figure 2", 架構圖, 方法圖, 流程圖 for a paper, wants to visualise a network from code or paper text, wants a diagram to look more like a top conference or less AI-generated, or asks for a drawio version. Also use when the user describes a method idea and wants to see it, sketch it, compare variants or talk it through with an advisor or coauthor, 把想法畫出來, 想法可視化, 討論用的圖, even if they do not say "figure". Not for data charts or result plots.
---

# Research Draw

Pick the job from what the user has, then read its guide in full before drawing.

| The user has | Guide | Result |
| --- | --- | --- |
| A paper, method text or code | [Paper figures](references/figure.md) | A finished figure that matches the source |
| An idea, a few sentences, a whiteboard thought | [Idea sketches](references/idea.md) | A draft picture plus a page of numbered points to discuss |

The difference is what counts as true. A paper figure may show only what the source says. An idea sketch has to fill gaps to be drawable at all, so it shows which parts are the user's and which are filled in. If the source is a draft with some parts undecided, draw it as an idea sketch.

An idea sketch grows into a paper figure. When the open points are settled, keep the same script, remove the markers and continue with the paper guide.

Both jobs draw with [figlib](scripts/figlib.py), which writes an SVG with native text and an editable .drawio file from one Python script. Python 3 with Pillow is required. Match the language of labels to the user's paper or request.

Unpublished ideas and drafts are private. Work in local files, and do not upload them or put their details in web searches unless the user asks.
