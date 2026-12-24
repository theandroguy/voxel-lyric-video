<p align="center">
  <img src="assets/banner.png" alt="The words Voxel Lyric Video built from 3D cubes on a moonlit seafront, with two block characters waving" width="100%">
</p>

<h3 align="center">Give your AI agent a song. Get back a 3D block-world music video.</h3>

<p align="center">
  <a href="#install"><img alt="Claude Code" src="https://img.shields.io/badge/Claude_Code-skill-D97757?style=for-the-badge"></a>
  <a href="#install"><img alt="Codex" src="https://img.shields.io/badge/Codex-skill-111111?style=for-the-badge"></a>
  <a href="#install"><img alt="Cursor" src="https://img.shields.io/badge/Cursor-skill-4B5563?style=for-the-badge"></a>
  <a href="https://www.blender.org"><img alt="Blender 5" src="https://img.shields.io/badge/Blender-5.x-E87D0D?style=for-the-badge&logo=blender&logoColor=white"></a>
  <a href="LICENSE"><img alt="MIT license" src="https://img.shields.io/badge/license-MIT-ff2338?style=for-the-badge"></a>
</p>

<p align="center">
  <img src="assets/showreel.webp" alt="Three clips from the demo playing side by side: kites on a rooftop, a girl whose footsteps grow flowers, and a flower opening at night" width="100%">
</p>

Every line of the song becomes its own little world. The words are built from cubes the moment they are sung, then
burst apart. The camera never stops, and it whips from one world into the next.

Your agent designs the scenes and writes them as code. Blender renders them on your own computer: no video
generation service, no credits, no watermark.

## Install

**Claude Code**

```
/plugin marketplace add theandroguy/voxel-lyric-video
/plugin install voxel-lyric-video@voxel-lyric-video
```

**Codex, Cursor and other agents that read `SKILL.md`**

```
npx skills add theandroguy/voxel-lyric-video
```

<details>
<summary>Install by hand</summary>

Clone the repo and copy the folder `skills/voxel-lyric-video` to where your agent looks for skills:

| Agent | Folder |
|---|---|
| Claude Code | `~/.claude/skills/voxel-lyric-video` |
| Codex | `~/.agents/skills/voxel-lyric-video` |
| Cursor | `~/.cursor/skills/voxel-lyric-video` |

</details>

You also need [Blender 5](https://www.blender.org/download/), [Python 3](https://www.python.org/downloads/),
[ffmpeg](https://ffmpeg.org/download.html), and Chrome or Edge. A graphics card makes rendering much faster.

## Use it

Give your agent the audio and the words:

> Make a voxel lyric video for `song.mp3`. Here are the lyrics: …

It finds when each word is sung, plans a world for every line, shows you stills, and renders:

- `song.mp4`: 1080×1920, 30 fps, for Shorts, Reels and Status
- `song-whatsapp.mp4`: a small copy that is easy to send

Want to steer it? Say so in plain words: *"set the second line on a train"*, *"make the ending warmer"*,
*"she should wear red"*. Only the scenes you change are rendered again.

## Twelve worlds to start from

<p align="center">
  <img src="assets/worlds.jpg" alt="Twelve scenes: moonlit bay, rooftop kites, newspaper tunnel, cup telephone at sunset, gramophone dance, paper plane, heart maze, girl on the moon, flowers from footsteps, beating heart with bells, opening flower, bay lit as a necklace" width="100%">
</p>

The demo is a complete one-minute film with original Hindi lyrics. Your agent borrows its techniques and designs new
worlds for your song.

## How it works

```mermaid
flowchart LR
    A[Song] --> B[Separate the voice]
    B --> C[Time every word]
    D[Lyrics] --> C
    D --> E[Turn words into cubes]
    C --> F[One scene per line]
    E --> F
    F --> G[Blender renders]
    G --> H[Video with the song]
```

| Step | Built with |
|---|---|
| Separate the voice | [Demucs](https://github.com/facebookresearch/demucs) |
| Time every word | [torchaudio](https://pytorch.org/audio) forced alignment |
| Shape Hindi correctly | Chrome's text engine and the [Mukta](https://fonts.google.com/specimen/Mukta) font |
| Draw the worlds | Blender's EEVEE renderer, scripted in Python |

## Run it without an agent

```bash
cd skills/voxel-lyric-video
python scripts/make.py demo            # copy the demo into ./songs/demo
python scripts/make.py glyphs demo
python scripts/make.py stills demo     # look at songs/demo/stills.jpg
python scripts/make.py preview demo    # a small video of the whole film (the demo has no sound)
```

For your own song:

```bash
python scripts/make.py setup           # once: installs the audio tools in ~/.voxel-lyric-video
python scripts/make.py new mysong path/to/song.mp3
# write songs/mysong/lyrics.txt, one line per row:  roman words | words to show
python scripts/make.py align mysong
python scripts/make.py glyphs mysong
python scripts/make.py render mysong
```

That already gives you a finished video with three simple worlds. To design your own, read
[the scene guide](skills/voxel-lyric-video/references/scenes.md).

## Questions

<details>
<summary><b>How long does it take?</b></summary>

On a laptop with an RTX 3050 (6 GB), a one-minute film takes about 2½ minutes as a preview and 14 minutes in full
quality. A stopped render picks up where it left off.
</details>

<details>
<summary><b>Which languages work?</b></summary>

It was built for Hindi. Any language can work if you can write the lyrics in Roman letters for the timing and the
Mukta font has the script: that covers Hindi, Marathi, Nepali and languages in Latin letters. For other scripts,
change the font in `make.py`.
</details>

<details>
<summary><b>Does it run on Mac and Linux?</b></summary>

The scripts look for Blender and Chrome on all three systems, but only Windows 11 has been tested. If something
isn't found, set `BLENDER` or `CHROME` to its full path. Reports are welcome.
</details>

<details>
<summary><b>Can I use any song?</b></summary>

Use songs you have the right to use. Platforms can mute, block or claim videos with copyrighted music, even when
the video itself is yours.
</details>

## License

[MIT](LICENSE). The videos you make are yours; the music in them belongs to whoever owns it.
