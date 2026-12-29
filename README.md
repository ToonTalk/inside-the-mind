# Inside the Mind

A science-fiction film that explains mechanistic interpretability to high school students.

**Watch it: <https://toontalk.github.io/inside-the-mind/>**

There are two versions (1080p, 24 fps, with captions you can switch on):

| File | Length | What is in it |
| --- | --- | --- |
| `out/inside-the-mind.mp4` | 1:04 | The first film: a ship flies into the mind of an AI, finds a *feature* (Texas), follows a *circuit* (Dallas → Texas → Austin), then swaps Texas for California to test it. |
| `out/inside-the-mind-extended.mp4` | 3:19 | The same, then **Why look inside?** (from 0:58), then **The making of** (from 1:56). The three parts are chapters. |

The captions are also separate files: `out/inside-the-mind-one-minute.srt` and `out/inside-the-mind-extended.srt`.

The `out/` files are too big for GitHub. The copies in `film/`, which the web page plays, are the same films in smaller files.

## How true is it?

**The Dallas experiment is real.** Anthropic, "On the Biology of a Large Language Model" (2025), on Claude 3.5 Haiku,
<https://transformer-circuits.pub/2025/attribution-graphs/biology.html>. The prompt was
"Fact: the capital of the state containing Dallas is"; swapping in California features made it say "Sacramento".

- The real circuit also has a shortcut straight from Dallas to Austin, beside the two-step path.
- Each "stand" in the film was a group of related features, not a single one.
- The method gives a satisfying picture for only about a quarter of the prompts the authors tried.
- A real feature is a direction among thousands of dimensions. The dots that line up only from one viewpoint
  are a picture of that idea; real features do not look like maps.

**So is the sum, 36 + 59** (same paper). One path works out roughly how big the answer is ("the sum is near 92"), another
works out that it ends in 5. Asked how it did it, the model described the school method: "I added the ones (6+9=15),
carried the 1, then added the tens (3+5+1=9), resulting in 95." In the film the AI's voice shortens this to "I carried the one."
The paper puts this down to two different kinds of learning: the model learned to *explain* sums by imitating written explanations,
but learned to *do* them another way. The film says the AI "didn't seem to know that about itself".

**Made-up answers and hidden goals** are given as hopes ("could help"), because that is what they are.
Anthropic has traced a circuit involved in made-up answers
(<https://www.anthropic.com/research/tracing-thoughts-language-model>). In a test with a goal planted on purpose, three of four
teams found it; tools for looking inside helped one of them, and the authors say it is too early to know how much such tools add
(<https://www.anthropic.com/research/auditing-hidden-objectives>).

**The chess result is real** but small: four grandmasters got better at puzzles built from ideas found inside AlphaZero
(Schut and others, 2023, <https://arxiv.org/abs/2310.16410>). The chess position in the film is made up; it is not from the study.

**The making of** shows real things: the film's own code, the ship's own parts, the times measured for the words you are hearing,
two pictures from the first round of tests, and every picture in the film up to that shot (4,336 of 4,647) placed on the mind.
The strings show 4, 5, 6 and 8 half-waves because the notes of that chord vibrate at very nearly 4 : 5 : 6 : 8.

## Making it again

| Step | Command |
| --- | --- |
| Record new lines, or named ones again (needs `OPENAI_API_KEY`) | `python tools/narrate.py [ids]` |
| See when every shot happens | `python tools/timing.py` |
| Try a few frames of a shot | `bash tools/test.sh 3 460,540` |
| Render shots 6 to 19 (skips frames that exist) | `bash tools/render_all.sh` |
| Score, effects and captions | `python tools/sound.py` |
| Put it together | `python tools/finish.py` |
| The address of *Look inside* on the last screen of both films, which then stand a few seconds longer | `python tools/ask.py make` |
| Smaller copies for the web page | `bash tools/web.sh` |

- `script.json`: the words, voices and directions for the voices.
- `tools/timing.py`: when each line and shot happens; pictures and sound both read it.
- `tools/kit.py`: ship, materials, lettering, camera. `tools/scenes.py`: shots 1–6. `tools/why.py`: 7–11. `tools/making.py`: 12–19. `tools/film.py` runs them.
- `tools/sound.py` and `tools/score2.py`: the music and effects. `tools/pictures.py`: pictures of the code and of all the frames.
- `making-of/`: the early mistakes, kept because the film shows them. `frames-one-minute-ending/` (not on GitHub): the last frames of the one-minute film.
- Everything in the picture and the music is made by these scripts; there are no stock models, images or recordings.
- Rendering skips frames that already exist, so delete the frames of a shot after changing it. Shots 12, 13 and 17 show frames of other shots, and 19 shows all of them.
- `index.html` is the web page; it plays the files in `film/`. A link such as `?t=37#film` starts the film at that second.

## Look inside: the page that goes with the film

**Open it: <https://toontalk.github.io/inside-the-mind/look-inside/>**

- **Ask**: pick one of 31 scenes and ask an AI about it: what is true, what is made up, how it was made.
- **The tiny mind**: a real neural network with 2,256 numbers that knows eight states. Find an idea in it, take Texas out and put California in, switch numbers off, or train a new one from noise in about two seconds. It needs no AI company and no account.
- **Your own film**: a notebook of eight questions, a partner that asks and does not write the story for you, a check against 19 facts with their sources, and a brief for making the film.

The same page has three homes. Who answers depends on where it is open:

| Where | Who answers |
| --- | --- |
| GitHub Pages (`look-inside/`) | Gemini, Claude or ChatGPT, with a key of the reader's own; without one, the page finds facts and scenes by itself |
| Gemini Canvas (`look-inside/canvas.html`) | Gemini, on the reader's Google account, with no key |
| claude.ai (`out/look-inside/`, not on GitHub) | Claude, on the reader's Claude account, with no key |

To put it in a Canvas, paste `tools/look-inside/canvas-short.html` into a new Canvas chat in Gemini with "Show this page exactly as it is". That small page fetches `canvas.html` from this site, so a push here updates every Canvas.

| Step | Command |
| --- | --- |
| Pictures of the scenes, `scenes.json` and `programs.json` (needs the full-size film in `out/`) | `python tools/look-inside/scenes.py` (`--data` leaves the pictures alone) |
| Train the first tiny mind | `node tools/look-inside/make-mind.mjs` |
| Make the copies for claude.ai and Canvas | `node tools/look-inside/build.mjs` |
| Test the tiny mind | `node tests/mind.test.cjs` |
| Test the page in all three homes, with stand-ins for the AIs | `node tests/page.mjs` |

- `data/notes.txt` holds everything the AI is told: the 19 facts, how the film was made, the tiny mind. Change it there, then build again.
- `js/mind.js`: the tiny mind. `js/lab.js`: the page around it. `js/guide.js`: what the AI is told and may do. `js/models.js`: keys and Canvas; the claude.ai copy goes without it.
- Real answers can be tried without a key: `node tests/real.mjs ask 8541` lets the page ask, and another Claude answers through files with `node tests/next.mjs ask`.

## Credits and license

Idea: Ken Kahn. Words, code and music: Claude (Anthropic's Claude Code), December 2026. Voices: AI voices from OpenAI.
This is not an official Anthropic film. MIT license: see [LICENSE](LICENSE).
