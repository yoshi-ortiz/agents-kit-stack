# Tree and beats files

Every stack writes the same two files into the run folder (`build/flow/<journey>/`), so the gate and the report never depend on a stack.

## `NN-<shot>.tree.json`

AccessKit-shaped, bounds in points from the stage's top-left; `scale` maps points to frame pixels.

```json
{
  "scale": 2,
  "nodes": [
    {
      "role": "window",
      "bounds": {"x": 0, "y": 0, "width": 420, "height": 200},
      "children": [
        {"role": "button", "part": "settings.sync", "name": "Sync now",
         "bounds": {"x": 20, "y": 81, "width": 82.5, "height": 24}}
      ]
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `role` | `window`, `button`, `checkbox`, `textfield`, `statictext`, `group`, … (AccessKit role names, lowercase) |
| `part` | The journey-addressable name, when the view has one |
| `name`, `description`, `value` | What assistive technology would read |
| `bounds` | Points, relative to the stage |
| `subrole` | Optional; `close`, `minimize`, `zoom`, `fullscreen` mark window chrome the gate skips |

Headless Swift trees list the window and its named parts only: SwiftUI builds no accessibility tree for a window that is never shown. The live drivers read the full tree.

## `beats.json`

One entry per journey step, in order: `{line, verb}` plus `frame`, `hold`, `mark`, `poster` on shots; `missing` on a failed `expect`; `refused` on steps headless cannot run; `error` when the runner stopped.
