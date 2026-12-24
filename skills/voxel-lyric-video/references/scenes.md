# Writing scenes

```python
def s0(t0, t1):                       # start and end of this scene, in seconds
    setup(sky, fog, sun)              # always first
    b = Boxes(); ground(b,-14,14,-9,30,.8,['#4c4f62','#565a6e']); tree(b,(5,9,0)); b.build()
    boy = Person(False, (-.8,0,0), rz=.3); girl = Person(True, (.8,0,0), rz=-.3)
    lamp((0,-4,4), '#ffd9a0', 400)
    camera(lambda t: mix(t,[(t0,(0,-8.5,1.6),(0,0,2.6)),(t1,(.6,-7.6,1.5),(0,0,2.7))]), t0, t1, (-1.6,0,0), (1.6,0,0))
    say(0, [('चाँद',0,-.4,.7,.4,WH,dict(until=2)), ('तले',1,.4,.7,.4,WH,dict(until=2)), ('हम',2,0,.7,.4,RED)])
```

`mix` and `say` are defined at the top of `examples/demo/shots.py`; copy them along with a scene.

## Building blocks (scripts/kit.py)

| Call | Notes |
|---|---|
| `setup(sky, fog, sun, fov=65)` | `sky`: `[(height -1..1, colour)...]`. `fog`: `dict(col,near,far,max)`. `sun`: `((rx,ry,rz) degrees, colour, strength, softness)`; positive rx lights the side facing the camera |
| `Boxes().add(place, size, colour, glow, rz, j)` | Still geometry in one mesh; `j` = colour variation. Tens of thousands are fine. Finish with `.build(name, parent)` |
| `ground house tree blob stars disc heart2d` | `disc` and `heart2d` return points for `vox` |
| `vox(P, col, size, t0, d0, off, t1, d1, out, vel, sway, spin, wrap)` | Animated cubes: arrive from `P+off` at `t0`, leave toward `out` at `t1`. Every argument can be per cube |
| `drift(n, corner, box, colours, size, vel, em)` | Endless petals, dust, confetti |
| `Person(girl, loc, rz, top)` | `.pose(armL,armR,legL,legR,head)`, `.walk(t0,t1,speed,amp,path)`, `.sway(t0,t1)`. Arms up and open: `armL=(2.9,-.6,0), armR=(2.9,.6,0)` |
| `bake(obj, fn, t0, t1)` | `fn(t)` returns `dict(location=..., rotation_euler=..., scale=...)` |
| `empty(parent, loc)` | A pivot for anything that turns or moves as one |
| `lamp(place, colour, power)` | Night faces need about 400 within 4 m |
| `camera(fn, t0, t1, win, wout, roll)` | `fn(t)` returns `(position, look_at)`. Whips are `(yaw, pitch, forward)`. For a joined cut, yaw or pitch out `1.6` goes with in `-1.6`; forward out `5` with in `-5` |

## Words

`('word', index in line, x, y, width, colour, {options})`; x and y run -1..1 across the frame.

- Words sharing a `y` (and `until`) are sized and spaced as one row. Keep rows at least .35 apart: Devanagari has
  marks above and below the line.
- Keep words in the top half, characters in the lower half.
- White for most words, one strong colour for the word that matters.
- `until=k` clears the word when word `k` is sung. `mode`: swarm, drop, rise, left. `out`: burst, fall, wind.
- `em` is glow, `dist` the distance from the camera. In a scene that dollies in a lot, use narrower words.

## Techniques in examples/demo/shots.py

| Scene | Shows how to |
|---|---|
| s0, s11 | Reuse one set for opening and ending; aerial to close-up in one move; lights switching on along a curve |
| s1 | Swinging objects, arms in the air |
| s2 | A falling camera, with words that fall along |
| s3 | Hearts travelling along a string on each word |
| s4 | Two people turning together, a big prop made from rings |
| s5 | A vehicle carrying people through moving clouds, flapping birds |
| s6 | A top-down world generated from a formula, someone running through it |
| s7 | A shape drawn in stars in time with a word |
| s8 | Tiles and flowers spreading from each footstep |
| s9 | Something pulsing on the beat, rings of sound, swinging bells |
| s10 | Hinged petals opening between two words |
