# Idea sketches

The user describes an idea in a few sentences. Give them a picture they can point at and argue with. A good sketch makes them say "yes, that part" and "no, not like that" within a minute.

## 1. Read the idea

Write down, in the user's own terms:
- **Problem.** What goes wrong today, on what kind of input?
- **Move.** The one thing this idea does differently.
- **Path.** What goes in, what happens in order, what comes out.
- **Bet.** What has to be true for this to work?

Then sort every part of the path into three groups:
- **Said.** The user stated it.
- **Filled in.** Needed to draw a complete path, and you chose a sensible default.
- **Open.** A real choice that changes the method, the cost or the claim.

Draw first and ask on the page. Do not interview the user before the first sketch, because people react to a picture better than to a questionnaire. Ask up front only if you cannot tell what goes in or what comes out.

Stay with the user's idea. Do not add modules to make it look more substantial, and do not promise results or novelty. If a part looks doubtful, say so as a point to discuss.

## 2. Choose the picture

- **If the user asks for a teaser** or wants to discuss the problem rather than the method, follow [teasers](teaser.md) for that picture and put the numbered points on the method sketch.
- **One main figure** that follows a single concrete example from input to output. Show what the example looks like after the key step.
- **If the idea reacts to its input,** such as easy versus hard, follow one example per case through the same network. Give each case one colour from input to output and write what differs at the end, such as the number of layers run.
- **Add a short "today" strip above or beside it** when the idea is a change to something familiar, so the difference is visible.
- **Two variants, side by side or as two figures,** only when one open choice changes the shape of the whole method. Keep everything else identical so the eye lands on the difference.
- Keep it to about 5 to 9 parts. Standard modules are one named block.

Use the composition, drawing language and line rules in sections 2 to 4 of [paper figures](figure.md). A sketch has the same visual quality with less detail. Where that guide asks for facts from a source, use the groups above.

## 3. Show what is settled

- **Said** parts have solid outlines.
- **Filled in** and **open** parts have dashed outlines (`dash=True`) and a numbered marker on a corner: `F.pin(1, x, y)`. For an arrow or a missing part, put the marker beside it.
- **If the user named a step but not how it works,** draw it dashed and say in the point that the step is theirs and the method is open.
- When the same undecided part appears twice, dash both and put the marker on one. Say in the point that it covers both.
- Three to six markers. Rank by how much the answer changes the method, and leave small defaults for the notes. Number them in reading order.
- An example input or output that you made up is illustrative. Say so in the caption. If it shows a physical scene, it can be [rendered in 3D](scene.md).

## 4. Write the discussion page

Write `idea.json` beside the figure. See [the example](../examples/idea.json).

```json
{
  "lang": "zh-TW",
  "title": "Short name for the idea",
  "summary": "The idea in one or two sentences, so the user can check you understood it.",
  "figures": [{"svg": "idea.svg", "caption": "What the example shows."}],
  "points": [
    {"id": 1, "kind": "open", "title": "When does it look again?",
     "why": "This decides the compute cost.",
     "options": [{"label": "When confidence is low", "effect": "Cheap, but needs calibrated scores"},
                 {"label": "Always once", "effect": "Simple, twice the cost"}],
     "drawn": 0}
  ],
  "bet": "What has to be true for the idea to work.",
  "test": "The smallest experiment that could show it is wrong."
}
```

- `kind` is `filled` for your default or `open` for a real choice. `drawn` is the index of the option shown in the figure. Leave it out if the figure shows none.
- Every marker in the figures has one point and every point has a marker. The script checks this.
- Give two or three options that a researcher would seriously consider, each with its consequence. Write plainly. The reader may be an advisor seeing the idea for the first time.
- `lang` sets the page's own wording: `zh-TW` or `en`.

```
PYTHONPATH="$S" python3 idea.py
python3 "$S/render.py" idea
python3 "$S/discuss.py" idea.json
```

S is this skill's scripts directory. The last command writes `idea.html`, one local file with no network access. The reader clicks a marker, picks an option or writes a comment, and copies the reply back into the chat.

## 5. Check

Open the rendered PNG and look:
1. Does it show the user's idea, or a nearby idea you know better?
2. Can someone outside the project say what is new after ten seconds?
3. Is everything you added dashed and numbered, or listed in your message?
4. Are the lines, label sizes and spacing as clean as in a paper figure? Lines drawn over an image need enough contrast to be seen.

Then open `idea.html` in a browser if you can and read it as the advisor would.

## 6. Discuss and redraw

Reply with the picture, the page path, the editable .drawio path and the one or two points that matter most. Say which numbers and images are only illustrative. When answers come back:
- Apply them in a new version (`idea_v2`) and keep the old one. Settled parts become solid and lose their marker. Keep the numbers of the remaining points, so earlier comments still make sense.
- An unanswered point stays open. Silence is not agreement.
- Keep the layout stable between versions so the change is easy to see. Say what changed.
- If an answer changes the main idea, update the summary and check it with the user.

When nothing important is open, offer to turn it into a paper figure.
