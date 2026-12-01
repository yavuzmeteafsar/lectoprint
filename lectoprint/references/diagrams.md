# Diagrams with diagram()

- `states`: list of `(name, x, y, flags)`. flags: `("start",)`, `("acc",)`, `("start", "acc")`, `()`, or `{"start": 1, "sdir": 215}` to set the start arrow direction in degrees (default 180 = from the left).
- `edges`: `dict(s=source, d=target, l=label, bend=curvature, lp=label position 0–1, off=label offset, ang=loop direction)`.
- For a pair of opposite arrows give both the same positive `bend` (10–16); they separate into two arcs.
- A loop (`s == d`) puts its label about 45 pt from the node; near the edge of the box turn the loop inward with `ang` or increase `h`.
- Use `lp` (0.25–0.4) on crossing edges to keep labels apart. Check every diagram in the preview.
