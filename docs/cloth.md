# Garment contact

Use `cloth` on a fitted mesh to advance one position-based step against a body.
Both parts must be in the same coordinate system. A named body stays visible.
Prefix its name with an underscore for a collision proxy.

```text
body = box(2)
panel = plane(1,1,at=(0,0,.995)) | cloth(body,gap=.01,reach=.04)
```

Rebuild from source and run the fixture from the repository root.

```bash
bazel build //:bob_with_symbols
export BOB="$PWD/bazel-bin/bob_with_symbols"
python3 bench/test_cloth.py
"$BOB" eval --scene --out /tmp/panel.obj examples/cloth.pipe
```

## State and units

The input part supplies current vertex positions. Each call returns a new mesh
with the same faces. For a moving body, provide the new collider and feed the
last two garment states back into the operator. Use consistent vertex order
and a fixed time step. There is no implicit history across evaluations.

```text
_body = box(2)
_rest = plane(1,1,at=(0,0,1.025))
_first = _rest | cloth(_body,drift=(0,0,-.004))
second = _first | cloth(_body,rest=_rest,previous=_rest,drift=(0,0,-.004))
```

| Keyword | Default | Effect |
| --- | --- | --- |
| gap | 0.003 m | Target clearance along the nearest face normal |
| reach | 4 × gap | Only triangles closer than this distance are candidates |
| steps | 5 | Relaxation passes per call, clamped to 1–32 |
| stiffness | 0.8 | Strength of the edge length constraints |
| tether | 0 | Fraction pulled toward the supplied rest positions each pass |
| damping | 0.1 | Fraction removed from the position difference before prediction |
| drift | (0,0,0) | Displacement per step, e.g. acceleration times squared time step |
| rest | current mesh | Reference edge lengths and tether positions |
| previous | current mesh | Positions used to infer velocity |

Use positive gap, reach at least gap, and stiffness, damping and tether in
[0,1]. Rest and previous must have matching vertex counts. The caller is
responsible for vertex correspondence. For a moving character, supply a
pose-relative rest target if tethering is enabled.

## Scope

Each pass averages edge corrections at shared vertices and projects near
contacts against outward-wound body triangles using Bob's spatial grid.
Check the output under motion. Sharp creases, open edges, deep overlaps
outside reach and fast movement can defeat the local projection.
This is a discrete vertex solver. It does not resolve triangle crossings,
cloth self-contact, friction or seam attachments. Smaller movement increments
and finer garment meshes help. A clearance check on the exported geometry
is recommended before using it in a shot.
