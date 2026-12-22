# I AM A WILD BEAST

A 4 min 40 s hand-drawn-style 2D animated short, narrated by the drawing in it.

Around 1260, in Novgorod, a boy of six or seven called Onfim got bored with his alphabet homework.
On the bottom of a birch-bark basket he scratched a beast with a curly tail, wrote *I am a wild beast*
beside it, and added a greeting to somebody called Danilo. The bark went into the mud between the log
streets and was dug up in July 1956. The film is about the drawing trying to deliver its message.

![The beast and the rider over the roofs of Novgorod](poster.jpg)

Watch: [`I_AM_A_WILD_BEAST.mp4`](I_AM_A_WILD_BEAST.mp4) (1920×1080, 24 fps, stereo)

## Made entirely in code

There are no image, font, sample or recording assets. Every texture, letter, figure and sound is generated here.

| file | what it does |
|---|---|
| `textures.py` | bark, tempera, mud, wood, crayon and grain, generated once into `_cache/` |
| `engine.py` | the brush: pressure lines, line boil, scratched strokes, cameras, easing |
| `glyphs.py` | a stroke alphabet (Latin and 13th-century Cyrillic), so captions are written rather than shown |
| `beings.py` | the beast, horse, rider, rake-handed people and the alphabet dragon |
| `world.py` | Novgorod, the log streets, Onfim at his desk |
| `deep.py` | seven centuries of mud, lost objects, the people who read the bark |
| `shots.py` | the film: 22 shots on a 96 BPM grid |
| `post.py` | light bloom and grain |
| `cues.py`, `score.py` | the score and sound effects, synthesized and cut to every pen stroke |
| `render.py` | renders the shots in parallel |
| `make.sh` | all of the above, in order |

```
pip install skia-python numpy scipy opencv-python-headless numba     # plus ffmpeg
./make.sh                                                            # about half an hour on 4 cores
```

## What is true and what is made up

**True, as far as scholars know:** Onfim, his age, the birch bark (letter no. 199), the beast, the words on it,
the greeting to Danilo, the alphabet exercises, the horseman he drew himself as, people with rake-like
hands and the wrong number of fingers, the log-paved streets laid one over another, the airless wet soil that kept
bark whole, and the excavation in July 1956.

**Invented:** how the bark was lost, who Danilo was (the film says "I think"), the battle with the alphabet, and
everything the beast thinks about in the dark. The wording of the greeting follows the usual English translation, and what
exactly the word for "beast" means in the inscription is still discussed.
