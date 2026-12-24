---
name: voxel-lyric-video
description: Turn a song and its lyrics into a vertical 3D voxel (block-world) music video, rendered locally in Blender. Every lyric line becomes its own world, words are built from cubes in time with the singing, and camera whips join the scenes. Works with Hindi and other Devanagari lyrics. Use when someone asks for a lyric video, voxel or block-style music video, kinetic typography for a song, a Hindi/Bollywood lyric reel, or a Short/Reel/Status video from an audio file.
license: MIT
---

# Voxel lyric video

You write Python scenes; Blender renders them. `scripts/make.py` runs every step. `<skill>` below is the folder
holding this file. Run commands from the user's working folder: projects are created in `./songs/<name>`.

## What you need from the user

1. An audio file, already cut to the part they want. 30 to 75 seconds works best.
2. The lyrics, every sung line including repeats.
3. Optional: a story, mood, characters, colours, must-haves, an ending, or a reference video. Follow what they give.
   If they ask to approve the storyboard or stills, stop there and wait for their answer. If they give a video, look at frames of it before designing.

Don't ask about anything else you can decide yourself. The song and lyrics must be ones they have the right to use;
say once that platforms may claim or mute copyrighted music.

## Workflow

```
python <skill>/scripts/make.py setup                    # once per computer: audio tools in ~/.voxel-lyric-video
python <skill>/scripts/make.py new NAME path/to/song    # creates songs/NAME
# write songs/NAME/lyrics.txt
python <skill>/scripts/make.py align NAME               # when each word is sung -> words.json
python <skill>/scripts/make.py glyphs NAME              # words as cubes -> glyphs.json
# design songs/NAME/shots.py, set END = song length + 2
python <skill>/scripts/make.py stills NAME [scenes]     # LOOK at songs/NAME/stills.jpg
python <skill>/scripts/make.py preview NAME             # small video with sound
python <skill>/scripts/make.py render NAME [scenes]     # final 1080x1920 + a small share copy
```

`setup` downloads about 1 GB, the first `align` another 1.2 GB, and a final render takes many minutes. Run those in
the background and tell the user what is happening. Check that Blender 5.x, ffmpeg and Chrome exist before you start;
if one is missing, ask before installing it.

**lyrics.txt**: one sung line per row, `roman words | words to show`, with equal word counts:
`chaand tale hum tum muskuraye | चाँद तले हम तुम मुस्कुराए`. The roman side is a-z only and spelled as it sounds,
because it drives the alignment. For lyrics already in Latin letters, repeat the line on both sides.
Fix obvious spelling slips in what the user pasted. If they
pasted Hindi in Roman letters, write the Devanagari side yourself, unless they want Roman letters on screen.

**Check the alignment.** Lines should start where singing starts. Words marked low confidence may be off; correct
`s` and `e` in words.json by hand. A whole line that is off usually means a missing or extra line in lyrics.txt.

## Design the scenes

Read `references/scenes.md` before writing any. Then:

1. Write a storyboard: one world per line, where the world *acts out* the words. "No news of me" is a fall through
   newspapers, not a person standing near a newspaper. Repeated lines get new worlds. Vary the light between neighbours.
   End by returning to the opening, changed.
2. Read `examples/demo/shots.py`: 12 finished worlds. Learn the techniques, but don't hand the user the demo's worlds
   again. Every video must be its own: take places, objects, era and colours from *this* song's words and mood, choose
   the characters' clothes (`Person(..., top=, hair=)`) and who appears to suit it, and pick a new opening and ending.
   Use a demo world only when the lyric truly calls for it, and then change its setting, palette and camera.
3. Write `shots.py`: one function per line, then `SH=[s0,s1,...]`. The starter that `new` creates already renders
   any song with three plain worlds, so you can check timing first. Never deliver those plain worlds as the
   final video unless the user asks for a quick one.

## Look, fix, repeat

Never go to the final render without opening the stills and the preview. Look for:

- words out of reading order (first words on top), cut off at the sides, or touching another row
- white words over the moon, white cloud or gold
- raised arms covering faces, faces in the dark, characters hidden by scenery
- something standing between the characters, such as a pole
- a cut where the two whips go in opposite directions
- the last word leaving before it can be read

Fix, re-run `stills` for only those scenes, look again. After the final render, check the finished file itself:
frames from start, middle and end, its length, and that the sound level matches the song.

## Facts that save time

- Times are absolute seconds in the whole video, never relative to the scene. `LN[line][word]` is `(start, end)`.
- Call `setup()` first and `camera()` before `say()`: words are placed using the camera's position.
- Sizes are metres. People are 1.85 tall, stand at z=0 and face -Y, toward the camera.
- `render` skips frames that exist. To redo a scene, name it: `render NAME 4`. If `END` or `words.json` changed,
  delete `songs/NAME/frames` first, because every scene start moves.
- A failed scene prints its log path. The traceback is near the end of it.
- Two scenes render at once, which fits a 6 GB GPU. Lower `ThreadPoolExecutor(2)` in make.py if memory runs out.
- Other commands: `make.py demo` copies the 12-scene demo (silent, original lyrics) into `./songs/demo`.
