# 3D scenes

Use this when a figure needs a picture of something physical and no real image exists. [scene.py](../scripts/scene.py) builds and renders small scenes with Blender. Its docstring lists every function.

## When it is worth it

- The same thing must appear from several cameras, before and after a change, or in several states: multi-view input, reconstruction, robotics, simulation.
- Objects overlap, stack, cast shadows or hide each other, and that matters to the method.
- The figure needs exact masks or depth that agree with the picture.

Use a real photo or a real result when there is one. Do not use 3D for network blocks, token rows or feature maps; draw those with figlib. A physical metaphor in a [teaser](teaser.md) is fine. One or two rendered subjects are enough for a figure.

## Without Blender

Run `python3 "$S/scene.py" --find` first, where S is this skill's scripts directory. If it finds nothing, continue without 3D: ask for a real image or draw a simple stand-in with figlib. Mention that installing Blender would allow a rendered scene, but do not install it unasked.

## Build

Write one scene script beside the figure script, so every picture can be rendered again. Run it with normal Python:

```
SCALE=.4 SAMPLES=16 python3 "$S/scene.py" my_scene.py     # quick look
python3 "$S/scene.py" my_scene.py                         # final
```

Blender's Python has no Pillow. Draw label art in a separate script and wrap it with `picture()`. [The example scenes](../examples/art.py) show an island, a robot arm and a cloud of points.

- **Model what identifies the object** at the size it will be printed: silhouette, main colours, one label or part. Small bevels make edges look real. Skip the rest.
- **Invent the products and logos.** Do not reproduce real brands.
- **Keep one scale, light and palette** across all pictures in the figure. Change only what the figure compares. Use the same objects for "easy" and "hard".
- **Check exposure.** White objects need a mid-grey surface behind them. If they fade into it, lower `sun` and `fill`.
- **Fill the frame.** Pictures shrink to a few centimetres, so crop close to the object.
- **Let physics stack things.** `settle()` gives believable contact. Try several random seeds and look at each result.
- **Measure what you label.** If a caption says "heavy occlusion", compute it: compare each item's visible mask with its mask when the other items have `hide_render = True`. State what the number means.

Render separate shots in parallel processes if they take long, two or three at a time.

## Put it in the figure

Crop a transparent PNG by its solid pixels, such as alpha above 40, because the soft shadow reaches further than it looks. Transparent PNGs go in with `F.image(id, x, y, w, h, png('shot.png'))`. Read a mask file with Pillow: pixel value 1 is the first item, 0 is background. Use it to cut out items or tint them.

Look at every picture before it goes in: nothing floats, sinks into the ground or passes through its neighbour, and labels are readable.

Rendered pictures are illustrations. Say so to the user and in the caption. An exact mask is the correct answer, not the output of a segmentation model, so never present it as a result.
