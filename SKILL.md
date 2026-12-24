---
name: bold-product-film
description: Make a bold, clear product or launch film in the style the user loved on Tanggap (22 Dec 2026) - huge type, dark and accent-colour floods, a real 3D product with weight, a camera that travels, then a rest to read. Covers picture, original music that lands on the picture, and real click sounds. Code-made with GSAP, Three.js, Playwright, FFmpeg and earshot. Use when the user asks for a product video, promo, launch film, motion graphics or explainer, asks for "the Tanggap style" or "like that video", wants an existing video to explain more without losing its energy, or wants a tune, theme, jingle or score for a video, music that "reacts" or "matches the beat", several tunes or genres to compare, or a given song sampled or remixed to fit a video.
---

# Bold product film

The formula: **one idea per shot, one big move to reach it, one rest to read it.** Energy comes from the camera and from weight. Clarity comes from
the order of ideas and the rests. Losing either one was rejected.

See `examples/tanggap-storyboard.png` (approved look), `examples/tanggap-opening.html` (the camera, bag and dots the user loved; it needs the Tanggap
project's own files to run), `starter/` (the picture, runs on its own) and `music/` (the tunes, read `music/MUSIC.md`).

Only music wanted? Go straight to `music/MUSIC.md`. Given a real song to sample or remix? `music/REMIX.md`.

## Order of work
1. **Read the product's real words first** (landing page, project notes). The film says what the site says.
2. **Write the story as plain lines**, one per shot, and show it: question the viewer has, example, how it works, the surprise, why it matters, who else
   it is for, name and address. A stranger must follow it with the sound off.
3. **Storyboard stills before motion.** Build every shot at its resting moment as real HTML at 1920x1080, tile them in order, and label NEW or KEPT.
   Get a yes. This is the step that finally worked: fast to make and easy to judge.
4. **Short moving mock** of the 2 or 3 hardest shots (about 15 s). If the amount of motion is in doubt, put it behind one number and show light, medium
   and full of the same moment in one labelled video. Get a yes.
5. **Build the rest.** Split into parts with an exact shared handoff frame. One worker per part, own file each.
6. **Music from the finished picture**, never from the plan. Follow `music/MUSIC.md`: put the moments on the beat, send 3 to 6 short tunes, write the
   full score from the one the user picks, then play it through the studio with layers saved for the logo.
7. **Clicks and landings last**, with the `Sound-designer` skill, on the same moments.

## Clear for a stranger
The user reads every line as someone who has never seen the product. Test each card with "what does that mean?" before sending.
- **Finish the sentence.** "One way: word pairs" failed ("one way to do what?"). "One way to find out: word pairs" works, because it answers the
  question on the card before it ("But do they?").
- **Say why before what.** "You think yours is modern and premium" comes before "So you put it here".
- **Say what a thing is for.** "Share one link" needs "Ask people what they see".
- **Introduce every idea before using it**, and give matching ideas matching time and wording ("One way to find out", "Another way to find out").
- **Show the range, then the pick.** Six word pairs, then "You pick two", shows the choice is the viewer's. Two pairs alone looked like the only ones.
- **Draw it the way it will appear later.** Modern and traditional run up and down on the map, so the card must not leave them sideways.
- **Never rest a point on an invented brand.** "They put you next to Supper" meant nothing; "They see you as familiar, not premium" did.
- **Say who and from what.** "They saw cheap" (who?) became "People saw cheap". "57 points apart" (what points?) became "57 points from your guess", with
  "The map is 100 points wide" under it.
- **Label a guess as a guess when it is made**, not two scenes later, and ask the question it raises ("Will other people see the same?").
- **Show the value of a claim.** "And where there's space" needs "Room for your next product".
- **Build up to a claim.** "See where you stand. And a spot nobody has taken." was "too vague, too abrupt". Name each thing on screen as it moves
  first ("This is you. These are your rivals."), then the finding ("Nobody looks modern and premium."), then the plain phrase people know ("There's a
  gap in the market. No product like this yet."), then the use ("Your next product / brand / logo / design could own it.", one word changing, so it is not only about products).
- **Show more than one case.** Different people means age, then gender, then another group, not one age pair. A list of uses changes the big word with
  each object ("Try your brand / shoe / poster / chair? / anything").
- **Show the literal thing named.** "Share one link" needs a visible link, not only a QR code.
- **One map, one look.** The same diagram keeps its ground, type and objects each time it returns.
- Plain wording over product terms: "You were this far off", not "This is the gap".
- End a problem with a next step: "Now you know what to fix" plus pointers to logo, colour and photo was a favourite.

## Look
- Three grounds only: ink, paper, accent. Change ground when the idea changes (dark for the promise, light for how it works, accent flood for the
  shock). Type in ink or cream; accent for the one thing that matters.
- One heavy display face, tight tracking. A small set-up line (100 to 170 px), then the key word huge (230 to 400 px): "You think it looks / **premium.**"
- Lines of 2 to 6 words, plain speech, second person. No jargon.
- One hero object in real 3D (canvas texture on a Three.js mesh, studio light), big, cropped by the frame edge when that helps, with small tilts.
  Supporting objects are renders of the same kind, so everything looks like one family. Use invented brands.
- Break the flat layout at least once: tip the map or page into perspective and stand objects on it.
- Model props properly. Phones, chairs and boxes drawn as flat outlines were rejected; a 3D phone that spins in from its back was liked. A phone
  screen must show the real thing being done.
- Hand-made marks look hand-made: a rough chalk ring with uneven width and overlapping ends (loved), not a perfect oval ("janky").
- If the words name an object, show that object: "Try your shoe" needs a shoe, not only its box.
- Posters and parody art: ask for a reference first. A guessed one was "terrible".
- Mark made-up numbers "Sample data".

## Motion
- **Camera:** one world, one camera (`starter/kit/camera.js`: `rig`, `mixCam`, `frame`). Go close to show one thing, pull back to show what it belongs to,
  ride along with a moving thing. 0.4 to 1.1 s, `expo.out` or `power3.inOut`, zoom 1 to 3, roll up to 4 degrees, then a full stop.
- **Weight:** fall fast (`power3.in`), squash on landing with one rebound (`kick`), small camera hit (6 to 14 px, gone in 0.25 s), neighbours lean.
- **Type:** the key word slams (scale 1.35 to 1 in 0.2 s), set-up lines come up quietly before it. It lands once and stays still: no
  bounce, wobble or camera shake on words. The user read that as "shaking or freezing". Weight belongs to objects only.
- **Explaining lines still need movement.** Still words over a still picture felt "a little bit off". Move the picture for each line: the camera leans to
  the part being named, those objects hop, the rest fade back. The words stay still.
- **Pause between set-up and answer:** about 1 s after "One way to find out:" before "word pairs." lands.
- **New information one layer at a time:** the line, then the dots, then the colour, then what the colour means.
- A small joke is welcome where it helps: the chair drops late, tilts, "chair?", then "anything."
- Give spinning objects room for their widest angle, and check the whole spin for overlaps.
- **Match cuts:** a shape becomes the next thing (accent flood shrinks into the logo ring, a pack folds into a dot, the logo opens into the map).
- Keep objects still while something is drawn around them.
- A full sentence gets an animated entrance and about 4 s on screen once complete. 2 s was too short to read.
- When words swap places, check every frame of the move for words crossing each other.
- Real people do not all agree: scatter a few dots away from the group.
- **Rest** 0.7 to 1.5 s after each big move, longer after a key line. Nothing drifts during a rest. Let the logo take its time.
- **Logo:** reveal the name the way the product's own site or app does (read its intro animation and reuse its shapes and timing).
- **End card:** one centred block: small logo, big two-line tagline in the site's words with the accent on the second line, address in a dark pill. A
  tagline and a bare address floating under a big logo "looks ugly".
- Never introduce a thing without showing where it came from. One answer became one dot before sixty dots arrived.

## Vertical versions (Reels, TikTok, Shorts)
Tested on the Tanggap 40 s and 15 s films. The user picked "our own" 40 s story over three single ideas, and called the 15 s pace good.
- **Two lengths, two jobs.** About 40 s tells the whole story. 15 s is for posting and carries **one idea only**: hook, name and offer, surprise, how it works, logo.
  Write the 15 s as its own story, not a trimmed copy. YouTube suggests 10 to 30 s for ads that want action, and under 60 s in general.
- **Hook on the first frame**, as words on screen. **Name the product and what it does within 3 s** (TikTok's own advice). In the 40 s the name came at 34 s, too late for an ad.
- **Clear areas at 1080x1920:** keep words, logo and address between y 270 and y 1248, and at least 65 px from the sides. Below y 900 also stay about 160 px from the right,
  where the like buttons sit. Meta asks for the bottom 35 % free on Reels ads. Pictures may run into these areas, words may not. Check with an overlay on stills.
- **Lay it out again, never crop.** Words on top, one big object below, one thing at a time. It must make sense with the sound off.
- **Pace of the approved 15 s:** 37 % almost still, 26 % big movement. Busier than a long film should be, fine for this length. Keep the address up for 1.5 s or more.
- **Joining music for a short:** cut on bar lines only, start 2 beats before a bar if the length needs it, and keep the song's real ending.
- Quiet light-switch clicks vanish under a full band. Use a crisper click (`click/modern_click_box_check_1120`) for buttons and pointers.
- Parody brands are fine for coursework, riskier in a public ad: say so before posting.

## Measure the pace (`python starter/pace.py film.mp4`)
| Film | Almost still | Big movement | Verdict |
|---|---|---|---|
| Loved 40 s cut | 19 % | 28 % | Great motion, a bit fast, hard to follow |
| Reference launch film | 65 % | 7 % | The user's reference |
| Over-corrected 47 s cut | 79 % | 0 % | Clear, but "a significant drop in motion" |

Aim for 45 to 65 % still and 7 to 15 % big movement. The numbers only warn you; the user decides.

## Sound
- The user rejected synthesized effects. Use **real recorded sounds** with a source page and licence kept beside each file. Taste: small, crisp, "clicky"
  (about 45 clicks in 13 s was their pick for a busy stretch).
- Music: quiet and sparse while explaining, a groove when the idea is complete, a full stop on the key word. Never copy a reference song. One theme that
  returns, with musical accents on the big moments only; the clicks carry the small ones. Details in `music/MUSIC.md`.
- Remixing a real song the user supplies: `music/REMIX.md`. Check the rights first, keep the song recognisable, add our own melody with the song's own sounds, and
  restart it only on beat 1.
- **The music must react to the story, not only land on the beat.** Low and dark on bad news, climbing on hope, the full beat as a reward, sparse when the
  screen is empty. The user chose the version that does this to carry on with. How: "Make the song follow the mood" in `music/REMIX.md`.
- No crash cymbals or noise whooshes ("rainy or sandy").
- Place each sound on the frame where the thing visibly happens. Check with frame differences; late thuds are noticed.
- You may not be able to hear. Say so, measure level and timing, and let the user judge.

## Mistakes to avoid
- When a fall is timed by its landing, hide the object until it really starts falling and start it fully off screen. Otherwise it hovers and waits (the user
  called it "buggy"). Check that every object lands where the viewer can see it.
- "Too fast" does not mean "remove the camera". Keep what they praised and add rests.
- Do not explain a change only in words. The user finds it hard to picture: send a still or a short mock first, then a few plain lines.
- Send only the changed parts as a mock, and keep the last approved film untouched.
- Give an honest opinion with a reason. The user asked for no yes-man.
- Do not change more than was asked. Say what stayed the same and what else changed.
- Do not call something "the same words and layout" without checking the frames.
- Do not show one example so much that the product looks like it is only for that.
- Always send full 1920x1080, even as a small file. A 720p copy was noticed at once as "not as sharp".
- Before sending, look at contact sheets every 0.25 s and at every 0.05 s through big moves: text collisions, half-hidden objects, black blocks in morphs.

## Tools
`python music/doctor.py` shows what is installed and how to get the rest.
| Tool | Job |
|---|---|
| GSAP, Three.js, Playwright, FFmpeg | Movement, 3D, frames, final file |
| [earshot](https://github.com/Leonxlnx/earshot) | Recorded instruments, and a check on the finished sound |
| [Sound-designer](https://github.com/subhamde25/sound-designer-skill) on [real-sfx](https://github.com/Clipwing/skills) | Places real recorded clicks (Mixkit files) on the frame |
| [music-production](https://github.com/owoevan-dev/music-skill) | Plays and mixes the final music, adds layers, checks the notes for clashes |
| [music-composition](https://github.com/SJY051/music-composition) | Reviews the tune and the scoring plan |

## Run it
Copy `starter/` into the project, `npm install`, then:
- `node render.mjs scene.html stills 0,1.5,3` for frames, `node render.mjs scene.html video` for `out/scene.mp4` (add `0-5` for a stretch), `node render.mjs scene.html beats moments.beats.json` to draw
  it with its moments on the beat.
- A scene draws everything from time t: `expose(duration, (t) => ...)`. No timers, so any stretch can be rendered in parallel.
- **Pages must not take turns on frames.** Chrome draws big letters slightly thicker or thinner depending on what that page showed before, so taking turns makes
  still words shimmer ("shaking"). `render.mjs` gives each page one unbroken stretch with a 45-frame run-up. Check with `python flicker.py out/scene.mp4` (needs numpy;
  reads the first 810 frames): flicks on words are a fault, flicks on an object that is settling are fine.
- If frames suddenly take over a second each while the computer is idle, Chrome is stuck saving the page. `--disable-gpu-compositing` (now in `render.mjs`) took it from
  1.5 s to 0.05 s with the same picture. For a long film save each scene piece as its own file, so a freeze costs one piece.
- On a small laptop, run one heavy render at a time.
