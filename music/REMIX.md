# Remix a real song for the film

Use this when the user hands over a song and says "use this", "sample it" or "remix it". What they mean by remix: **the real song stays clearly
recognisable, with a new melody of ours on top, and everything on the beat.** Only cutting and rearranging the song was not enough ("I want new melody,
like imagine people remixing songs").

Tested on 23 Dec 2026 with two songs. The user called both remixes "good", then asked for tighter beats and the song's own instruments, and wanted both
for the film. They have not commented on the sound of that last step in detail.

## First: may we use it?
Ask where the song is from. Real audio goes in only if it is free, licensed for this, or the user's own. For a released song, borrow the feel only (speed,
build, balance) and write our own notes. Files converted from a website carry no title or licence, so say the licence needs checking, **including
whether it allows edits**, before anything is posted.

## Order of work
1. **Measure the song** with `remixkit.py` (run it with earshot's Python):
   - `beat song.mp3 24 64` gives the speed and the time of a beat. Use a stretch with drums. Results like 88, 176 and 117 are the same pulse
     counted differently: pick the one whose beats sit on the drums.
   - `drops song.mp3` lists the biggest jumps in loudness. If the user names a time they like, that wins; the list can miss a quieter drop.
   - `chords song.mp3 48.26 64.33 4.02` guesses the chord for each stretch (use two bars). Treat it as a guess and check it against the bass.
2. **Put the song's drop on the film's first big answer.** The user liked it there.
3. **Map every moment to the song's beats.** Biggest moments on beat 1 of a bar, others on a beat, fast lists on every beat or half beat.
4. **Fit the picture at natural speed.** Change the scene's own cue times where a move needs to shift, and lengthen or shorten only stretches where nothing
   moves. Then check frames: no hold in the middle of a move, no skip that changes any pixels, and the last seconds not sped up by a leftover end time.
5. **Arrange the song:** quiet or muffled opening, sound closing in, a very short silence, the drop, a stutter where things fall away, the drop again.
6. **Write the new melody** on the song's chords (read the guides in `MUSIC.md` first). Leave it out of the opening, start it at the drop, bring its first phrase back at the second
   drop, and save the highest notes for the end.
7. **Play it with the song's own sounds** (next part), then mix and check.

## Play the melody with the song's own instruments
The user liked our added notes but asked for "exactly the same instruments used on the original song". Cut them out of the recording:
- Look for a place where the instrument plays almost alone. **Try the ending and the intro first.** `notes song.mp3 186 192` lists each note, its length and
  what else sounds with it. One strong note plus its own octaves is clean; three equal names is a chord.
- Take 3 or 4 different notes near the melody's range, so none is shifted far. If the melody is too high, move it down an octave.
- `Sampler` keeps only that note's own tones, tunes it (raw cuts were up to 15 cents sharp) and starts it on time:
```python
from remixkit import Sampler, read
song = read("song.mp3")
s = Sampler(song, {61: (186.03, .46), 66: (186.50, .40), 68: (186.91, .58), 69: (187.51, .35)})
s.play(out, second=11.36, q=64, length=.45)
```
- Notes cut out of chords can sound hollow. Say so when sending.
- Take extra drum hits from the song too, cut to about 0.15 s.
- Soft chord notes in the melody's gaps and a light echo in time with the beat fill it out. Keep them well under the melody.

## Make the song follow the mood
On the beat is not enough. The user said the best thing about the tune written for the film was that "the musics mood follow the video", and that the
real song "doesnt really do that". After reshaping the same song by mood, they chose that version to carry on with (Tanggap, 3:24, not final yet).

1. **Write one feeling per scene** beside the bar numbers, then compare: a song normally drops where the bar count says, not where the story does.
   The clearest miss was the party beat arriving on the bad news.
2. **Change only the scenes that don't match.** Leave approved parts alone and check that their sound is unchanged.
3. **Use the song's own parts:** its quiet bars, one held chord, a muffled or opening filter, a short silence, and its full beat as a reward.
4. **Rewrite our small melody for each mood** as well, so it says the same thing as the picture.

| Scene | Feeling | Music |
|---|---|---|
| "cheap" | bad news | short silence, one hit, then low and dark, no beat |
| what to fix | hope | the filter opens, notes climb |
| the bag lands in the right place | reward | the full beat returns |
| "Nobody looks modern and premium" | curious | pull back for a bar, then build to the gap |
| one dot becomes a crowd | growing | muffled, opening up as dots arrive |
| young group, then older group | two voices | a high phrase, answered by a low one |
| the map with no words | empty | soft and bare, the beat returns with the packs |

Send about 40 s around the clearest mismatch first, then do the whole film after a yes. Check loudness for each bar, long notes against the chords, and pops
at the joins.

## What went wrong, and the rule
| What the user said or what broke | Cause | Rule |
|---|---|---|
| "I'd prefer more on beat" | After the stutter the drop restarted on beat 4 of a bar, so all that followed felt shifted, although every hit was on a beat | Restart the song only on beat 1, and count whole bars |
| "That rainy or sandy sound" | A crash cymbal we added: pure hiss, 20 dB over the song, ringing for seconds | No crash cymbals or noise whooshes. Short claps. Find the culprit by running `hiss` on each layer's own file |
| Clicks could not be heard | The song is much denser than our own tunes | Raise each click until it is level with the music above 1.5 kHz, and dip the music slightly for a moment under it |
| Melody covered the song | It was 6 to 10 dB louder in the same range | Aim for 0 to 4 dB over the song, and dip the song's middle a little while the melody plays |
| Muddy lows | The song already has a heavy bass | Do not add another |

`hiss layer.wav` prints each second, its level and how noisy it is: near 0 is a clean tone, about 0.5 is pure hiss.

## Send it
- Two songs: finish both, then join them back to back in one video with a small table of the times to compare. The app's preview does not play videos on a
  local page.
- If the user wants both, make two films, one per song.
- You cannot hear it. Name two or three exact seconds to listen to.
