# Bold product film

A skill for Claude Code that makes short, bold product and launch films from code: huge type, one idea per shot, a 3D product with weight, original music that lands on the picture, and real recorded clicks.

**This is just a fun skill.** I picked it up while doing my final-year project, [Tanggap](https://tanggap.app), when I needed a video for it and got a bit carried away. It's not a serious product, so use it, change it and have fun with it.

![Storyboard](examples/tanggap-storyboard.png)

## Install
1. Put this folder in your skills folder, `~/.claude/skills/` (on Windows, `C:\Users\<you>\.claude\skills\`):

       git clone https://github.com/hwhwbw-root/bold-product-film ~/.claude/skills/bold-product-film

   To get updates later, run `git pull` inside that folder.
2. Start a new Claude Code session.
3. Ask for something like "make a 15 second launch film for my product", or type `/bold-product-film`.

## Make it yours
The colours, fonts and coffee bag are just the defaults from Tanggap. Tell Claude your brand colours, font and product, or change them in `starter/kit/`. What stays is the style: big words, one idea per shot, and a pause to read.

## What you need
**For the picture:** Node.js, and ffmpeg on your PATH. Inside a copy of `starter/`:

    npm install
    npx playwright install chromium
    node render.mjs scene.html stills 0.5,1.5,3
    node render.mjs scene.html video

**For music and clicks (optional):** run `python music/doctor.py`. It lists what is missing and how to get it. These are separate free projects by other people, each with its own licence.

It was made and tested on Windows. The picture part should work on Mac and Linux but has not been tested there. The music scripts use Windows paths, so they need small changes elsewhere.

## Good to know
- The notes describe one person's taste ("the user liked", "the user rejected"). Change them to match yours.
- You don't need Tanggap to use this skill. `examples/` just shows code from the original film, so you can read it but not run it. To make your own video, start from `starter/`.
- The coffee brands in the storyboard are parodies made for coursework. Do not reuse them in an advert.
- Check the licence of any song or sound before you post a film.

## Credits
- Fonts: Bricolage Grotesque and Hanken Grotesk, SIL Open Font License (see `starter/assets/`).
- Tools it works with: GSAP, Three.js, Playwright, FFmpeg, [earshot](https://github.com/Leonxlnx/earshot), [Sound-designer](https://github.com/subhamde25/sound-designer-skill), [real-sfx](https://github.com/Clipwing/skills), [music-production](https://github.com/owoevan-dev/music-skill), [music-composition](https://github.com/SJY051/music-composition).

## Licence
MIT for the skill itself (see `LICENSE`). The fonts keep their own Open Font License.
