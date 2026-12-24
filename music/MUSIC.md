# Music for the film

The formula: **one short theme the viewer can hum, a few big moments it lands on, and three or more short versions the user picks from.**

You cannot hear. Say so every time you send music, give your reasons as "from how it's written", and let the user's ears decide.

**Given a real song to use?** Read `REMIX.md` instead of steps 1 to 6 below, and come back here for the guides and the checks.

## What does what
| Tool | Job |
|---|---|
| `tunekit.py` | Plays the notes you write, mixes, saves a WAV and a list of the notes |
| `samples.py` | Makes the instruments once with earshot, into `~/ai-tools/tune-samples` |
| `studio_bank.py` | Run once after `samples.py`: puts the earshot instruments inside the `music-production` studio |
| `studio_play.py` | Plays a saved tune through that studio: slightly human timing, a proper mix, extra instruments. `studio_play.py out/tune1.json` |
| `timing.py` | Puts the picture's moments on the beat and writes `moments.beats.json` |
| `../starter/render.mjs` | `node render.mjs scene.html beats moments.beats.json` draws the scene again at the new times (sharp). For a finished video with no source, use `timing.py --video` |
| `compare.py` | Builds the tap-to-compare page with a "Copy my pick" button |
| `check.py` | Loudness and peak, plus a note review by the `music-production` skill |
| `levels.py` | Finds clicks hidden under the music and ones that are too loud: `levels.py film.mp4 cues.json sfx_track.wav` |
| `remixkit.py` | For real songs: finds the beat, drops, notes, chords and hissy sounds, and cuts the song's own notes into an instrument. See `REMIX.md` |
| `doctor.py` | Lists what is installed and how to get what is missing. Run it first on a new computer |
| `Sound-designer` skill | Click and landing sounds, done after the music on the same moved moments |
| `music-composition` skill | Read before writing any tune (see Read the guides) |

Run everything with earshot's Python (it has NumPy and SciPy): `~/AppData/Roaming/uv/tools/earshot/Scripts/python.exe`.

## Order of work
1. **Taste first.** If the user has no style in mind, send 3 to 5 genres on the same 15 to 20 s of film. Keep the scenes and clicks the same.
2. **List the moments** from the finished picture: time, name, and size (`big`, `small`). `timing.py` puts them on the beat.
3. **Choose the big hits.** About one every 5 to 12 s: the question, the shock, the answer, the logo. Only these get a musical accent. The clicks
   carry the small ones.
4. **Write a theme** of 2 bars, 4 to 6 notes, with one leap or one rhythm that makes it recognisable. Plan where it returns: alone and unfinished at
   the question, low or minor at the bad news, climbing back at the fix, complete at the logo.
5. **Send 3 to 6 tunes with different characters** on the same scenes: same instruments, same loudness, so only the tune changes. Two scenes are
   enough (the opening and the logo). Give each a name and a five-word description. Say which you'd pick and why.
6. **Take the pick, or a mix** ("start of 5, end of 2"), and write the whole film from that one theme. Save it as a new version and keep the old one.
7. **Play the picked tune through the studio** (`studio_play.py`), with extra layers for the big moments (see Layers). Sketch with `tunekit`, finish
   with the studio.
8. **Add the clicks** with `Sound-designer`, using the moved times. Mix without lowering the music under each click.
9. **Check before sending** (below), then send the page or video.

## Read the guides before writing (required)
Do this before writing any tune, not only when one feels weak. In `~/.claude/skills/music-composition/references/`:
- `songwriting/hooks-and-memorability.md` and `melody/melodic-construction.md`: what makes a tune stick.
- `genres/media-and-commercial-music.md`: music for ads and logos.
- The page in `genres/` for the style being tried, and `rhythm-groove/groove-and-feel.md` for its beat.

Say which pages were used. For a hook they add: keep its core within about five or six notes of range, repeat it, give it one odd thing (a jump, a rhythm or
a sound), and put the highest note past the middle of the line.

## Polish the picked tune with the studio (tested once, user's verdict pending)
After the user picks a tune, keep its notes exactly and improve what is around it. Studio = `~/.claude/skills/music-production/scripts`.
1. **Rounds:** `studio.py round song.json --config ... --output r1 --reference jazz`, fix what it asks, then `--previous r1` for the next. New folder each time.
2. **Reference:** `--reference` takes a built-in style or a WAV the user supplies. Match its balance, style and build, never its melody.
3. **Chords:** `blocks.accompaniment(...)`, giving it the tune and bass as plain note lists so chords stay out of their way.
4. **Drums and bass:** `blocks.drums` and `blocks.bass`. Map the drum keys to the kit in use. Leave the stop and the final hit to your own notes, or two notes clash.

First test (Quirky detective): review questions 6 to 1, low end 14.6 dB too thin to about 4 dB, tune unchanged, hits within 10 ms of the picture.
Always check the tune is note-for-note the same afterwards, and offer a light and a stronger version.

## A good tune comes first
In the user's words: "what I like is good tune and good composition". Instruments and genre are only how it is dressed. Never assume a favourite sound:
past picks were the best of what was offered. Get the tune right on one plain instrument before choosing a band.

Before sending a tune, check it against this list (from the melody and film guides in `music-production` and `music-composition`):
- **One small idea**, 2 to 8 notes, with its own rhythm. Someone could hum it after hearing it once.
- **Mostly steps, with one leap that stands out.** After a leap towards the top or bottom of the range, turn back.
- **Say it, say it again slightly changed, go somewhere else, finish.** Not a new idea in every bar.
- **It breathes.** Phrases end on a held note or a rest.
- **Question, then answer.** The first phrase ends open; the second ends at home.
- **One peak.** Keep the highest long note, the fullest band and the loudest moment for the logo.
- **A little pull.** Now and then a strong-beat note that leans on the chord, then settles by a step.
- **Chords that move with a purpose.** One surprise chord just before a big moment, then home.
- **Same theme, new clothes.** For a new scene change its height, chords, speed or instrument, and keep its shape recognisable.
- **Thin out just before the big moment**, and let it settle after.

These are tendencies from research, not proof that a tune is good. The user's ears decide. For a full film score also read
`references/film-score.md` and `references/climax-and-melody.md` in `music-production`.

## Beat map first, then the tune
The full film score (version 6) came back as "it doesn't really play the music on beat", although its big hits were within 20 ms. Causes: 73 of its 92 long
tune notes started between beats, half the bars had no steady drums, and moments sat between beats. The user suggested mapping the beats first.
1. List every visible moment and give it a **whole beat**, big ones on beat 1 or 3 of a bar. Moving a moment 0.3 s is fine; more needs a look.
2. Lay a steady, plain pulse under it. Stop it only on purpose, and start again on beat 1. Restarting on beat 4 put every later hit on a beat and still felt "off".
3. Write the tune onto the map: the **long** note lands on the moment, short notes lead into it. Syncopation goes in the backing, not the tune.
   **Never send a stretched video** (`timing.py --video`): it repeats and skips frames, and the user saw it as laggy at once. One test clip froze 38 times
   mid-move; redrawing the scene at the new times brought it to 6 (the original had 4). Redraw with `render.mjs ... beats`, ease between speeds.
   Some recorded instruments speak late, so start their notes early: violin about 50 ms, whistle 40, trombone 80, `bass_sneaky` bass 30 to 40.
   Measure each part's own track, then check the slowest single moments, not only the average.
   **Time-warping is for mocks only.** The user noticed the slow and fast stretches and wants the final to feel built for the music. For the final, edit the scene's own
   cue times: every move keeps its natural length and easing, starts early enough to land on its beat, and spare time becomes a still hold. If a gap is too short for the
   move, give it more beats or change the music, never play it faster.
   **How to do it without rewriting every scene:** `examples/natural-cues/` (from the Tanggap film, needs that project's files). The beat map gives each moment a new time; each move finds its
   own landing in the old film and plays at its normal speed around the new one. Spare time goes into the stillest frames.
4. Move the clicks with the picture. Count the moments that have a tune note, and measure the finished sound against the picture.
This is not a note on every tiny movement: fast runs of small moments stay with the clicks.

## What this user liked and rejected
- Liked so far, out of the options they were given (not fixed tastes): Groovy Jazz, a playful piano that seems to improvise along with the picture, bossa nova, clicky electronic. Picked "Half and
  half": marimba and piano together, plucked chords, electronic beat, bossa rhythm, 110 BPM.
- "Why does all sound the same": versions that differ only by muffling or volume. Change the **notes**, rhythm, chords or instruments.
- "More beat matches" was then taken too far. A lead note on all 195 moments left no melody to remember, and the film came back as "needs changes".
  Big moments get the music; small ones get a click.
- Studio versions of the same tune were "very close" to each other. They agreed to use two together: their own instruments with the studio mix in
  the calm parts, and the bigger band (guitar, flute, then strings and bells) at the big moments and the logo.
- Recorded instruments: "both good but everything new wins" (Steinway, recorded marimba, upright bass, guitar, flute, strings and bells, with the
  electronic drums kept).
- Choosing between tunes worked far better than fixing one tune by description.
- Noisy sounds are disliked: a crash cymbal and a noise whoosh were "that rainy or sandy sound". Mark big moments with low hits, short claps and silence.
- Remixes of real songs with our own melody on top went down well. See `REMIX.md`.
- Short clips and few words. A table of names, then one question.

## Writing notes with the kit
```python
from tunekit import Kit
s = Kit(bpm=110, seconds=20, zero=2.0)
HOOK = [(0, 72, .7), (.75, 77, .7), (1.5, 76, .45), (2, 72, 1.4)]
s.comp(0, "Fmaj9")
s.lead(0, HOOK)
s.beat(0, 8, "rkh")
s.big(8, "Bbmaj9")
s.save("tune1", folder="out")
```
- Time is in **beats from `zero`** (seconds in the video), so negative beats are allowed. A tune is a list of `(beat, note, length)`, with 60 as
  middle C.
- Chords are named (`Fmaj9`, `Gm9`, `C13`, ...). See `CHORDS` in `tunekit.py` and add to it.
- Instruments: `p` grand piano, `m` marimba, `z` plucked strings, `r` electric piano, `b` upright bass. Drums: `r` rim, `k` kick, `h` hat,
  `s` snare, plus `drum(beat, name)`.
- `example.py` makes three tunes and a comparison page. Copy it and start from there.

## Layers
From the arrangement guide in `music-production` (`references/arrangement.md`):
- Usually no more than about four things at once: tune, rhythm, bass, soft background. Instruments playing the same line count as one.
- Tune on top. Everything else lower, softer and out of its way.
- Add layers one at a time, and save some for the ending.
- Take something away just before a big moment.
- Give the background its own rhythm. It should answer the tune, not copy it.

Add studio instruments with `s.layer(part, sound, beat, notes, length, loudness, role, level, pan)` before `save`:
```python
s.layer("strings", "default 0:48", 8, [58, 62, 65], 4, .6)
```
They are heard only through `studio_play.py`. Add `--recorded` to play the tune on the Steinway, recorded marimba, strings and upright bass. Sounds: `default 0:24` nylon guitar, `0:73` flute, `0:48` strings, `0:9` bells, `0:42` cello. Roles:
`harmony`, `countermelody`, `texture`, `accent`. Level about -30 (lower is quieter).

The studio keeps the film's tempo fixed and leaves kick and crash as written. If a hit must be exact, use `--straight`.

Not used yet: its chord-voicing helper, its groove and bass writers, its round-by-round score review, and its effects.

## Better recorded instruments
There are 31 free sets (compressed, about 1 GB; checked 22 Dec 2026: free for any use, no credit). `studio_bank.py` adds them beside the
earshot instruments. Use them in `s.layer`:
| Sound | Name |
|---|---|
| Steinway piano, marimba, vibraphone | `vcsl 0:0`, `vcsl 0:12`, `vcsl 0:11` |
| Nylon guitar | `iowa_guitar 0:24` |
| Flute, bells, strings | `vsco 0:73`, `vsco 0:9`, `vsco 0:48` |
| Upright bass | `bass_sneaky 0:32` |

Full list: `references/soundbank-presets.md` in `music-production`. Bowed strings swell slowly (about half a second), so do not rely on them to mark a hit.
On a new computer: `fetch_soundbanks.py --tier lite --delete-sources` in that skill, writing to `~/ai-tools/music-skill/.runtime/all-instruments.json`, then
run `studio_bank.py` again. About 1.6 GB to download.

## Craft rules
- The lead sits around notes 65 to 84, above the chords. Chords sit around 52 to 67, bass under 57.
- Long lead notes must not be one semitone from a chord note. `save` prints any "rubs"; fix them or have a reason.
- Quiet and sparse while the film explains. Add drums one layer at a time. Full band only when the idea is complete.
- Leave a gap just before a big hit, so the hit is felt.
- End the opening on a note that sounds unfinished. End the film on the home note.
- Moving a picture moment by up to about 0.3 s to reach the beat is fine. More than that shows.
- If the user sends a sample track, match its style, speed, instruments, mood and build, with a new melody.
- Write original tunes. Never copy a reference song's melody, and tell the user you have not checked for likeness to existing songs.

## Checks before sending
- `python check.py out/tune1.wav out/tune1.json`: aim for -16 to -18 LUFS, peak under -1 dB. Versions being compared must be within 1 LUFS.
- Read the note review. It finds problems; it does not judge whether the tune is good. Expected and fine: the soft A against B flat inside `Gm9`, notes
  "transposed more than 4 semitones" (that is its own piano, not ours) and "no plan".
- `earshot realness file.wav` is a rough guess at how real it sounds. "Uncertain" is worth telling the user.
- On a finished film, run `earshot critique film.mp4` and `levels.py` before sending, not after.
- Open the comparison page and press every button.
- Look at frames after retiming: colours unchanged, nothing skipped.

## Licences
- What earshot renders was checked on 22 Dec 2026: free for any use, commercial too, no credit.
- Mixkit click sounds and any borrowed music track have their own terms. Read them before publishing.
