# Contributing a background

Thank you for making something for other drivers. Everything you need is on this page.

## 1. Sizes

| Screen | Size | Name |
|---|---|---|
| Main screen | exactly **2560 × 1440** | `<set>_main.webp` (or `.jpg` / `.png`) |
| Instrument screen | exactly **4032 × 284** | `<set>_strip.webp` (or `.jpg` / `.png`) |

- `<set>` is your set's name in lower case, using letters, digits and `_`, for example `desert_dusk`.
- The main picture fills the whole screen. The car's own top bar (the top 90 rows) and bottom bar
  (the bottom 131 rows) sit over it with their icons, so keep those areas calm.
- A set has both halves. A single picture for one screen is fine too.
- File size: at most **3 MB** for the main picture and **1.5 MB** for the strip.
- **Through the form, any size works:** your picture is resized to fill the screen (the middle is
  kept), and saved as WebP under the limit. Check the preview to see what was kept. GitHub accepts
  pictures up to 10 MB in the form. To use the tool yourself: `python tools/fit.py <picture> main <out.webp>`.
- Colour: sRGB, with no transparency. You can send JPEG or PNG; approved pictures are converted to
  WebP for the cars.

## 2. Design rules

- **Templates:** [`templates/`](templates) shows where the tiles, the dock, the car's gauges and the
  warning lamps sit. Design around them.
- **See the real thing:** [`templates/reference_strip_factory.png`](templates/reference_strip_factory.png)
  is a screenshot of the instrument screen with the car's own speedometer on it.
- **Main screen:** tiles and text sit on top of your picture, slightly blurred and darkened. Large,
  calm areas work best; small detail and text get lost.
- **Instrument screen:** your picture sits behind the car's own gauges and warning lamps.
  - Keep it **dark and low in contrast**, especially in the left third, where the gauges are.
  - Avoid red, amber or green spots that could look like a warning lamp.
- **Content:** no logos or brands (car makers' included), no real people, no text, and nothing
  offensive.
- **It must be your own work.** Photos you took and art you made are fine. Pictures from the
  internet are not.

## 3. Videos (moving backgrounds)

A short loop can be sent instead of, or as well as, a picture. Videos that break these rules can
stutter or freeze on the car, so the checks refuse them.

| | Main screen | Instrument screen |
|---|---|---|
| Size | 2560 × 1440 (1920 × 1080 also accepted) | 4032 × 284 (4032 × 288 also accepted; the bottom 4 rows are cut off) |
| Codec | H.264 (AVC), High profile, level 5.1 or lower | same |
| Frame rate | 30 fps (25 accepted), constant | same |
| Bit rate | at most 8 Mbit/s | at most 4 Mbit/s |
| Length | 5 to 30 seconds, looping seamlessly | same |
| File | `.mp4`, **no sound track**, at most 30 MB | `.mp4`, no sound, at most 15 MB |
| Name | `<set>_main.mp4` | `<set>_strip.mp4` |

- **Through the form,** GitHub accepts videos up to 10 MB. Send larger ones with a pull request.
- **Also send a still picture** of the same set. The car shows it while the video loads, when
  videos are switched off, and if the video cannot play.
- **Calm motion only.** Nothing may flash more than 3 times a second, and the instrument screen needs
  slow, low-contrast movement.
- **Making one with ffmpeg:**

  ```
  ffmpeg -i input.mov -an -c:v libx264 -profile:v high -level 5.1 -pix_fmt yuv420p -r 30 -g 30 -b:v 7M -maxrate 8M -bufsize 16M -vf scale=2560:1440 -movflags +faststart <set>_main.mp4
  ffmpeg -i input.mov -an -c:v libx264 -profile:v high -level 5.1 -pix_fmt yuv420p -r 30 -g 30 -b:v 3M -maxrate 4M -bufsize 8M -vf "scale=4032:284" -movflags +faststart <set>_strip.mp4
  ```

## 4. Sending it

- **Easiest:** [open a submission](../../issues/new?template=submit-set.yml). Drop your files into
  the form, give the set a name and the name to show, and tick the two boxes. A pull request is made
  for you.
- **With Git:** add a folder `sets/<set>/` holding your files and a `pack.json`:

  ```json
  { "title": "Desert Dusk", "author": "Sara K.", "licence": "CC-BY-4.0" }
  ```

## 5. Credit and licence

- Your name shows on the set in the car. Without one, your GitHub username is used.
- Everything is shared under **CC BY 4.0**: anyone may use it as long as you are credited.
- You can rename yourself or remove your work at any time by opening an issue.

## 6. What happens next

Your submission moves through the labels **sent → checks passed → in review → approved → on cars**.
Only the maintainer approves. If changes are asked for, update your files and the checks run again.
