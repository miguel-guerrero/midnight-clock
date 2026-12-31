# midnight-clock

A world clock for the iPhone that counts down the last minute of the day in any time zone, with one sound per second for the last or first N seconds. Plain HTML and JavaScript, no build step. It works offline after the first load.

## Put it on an iPhone

1. Host the files over HTTPS. For GitHub Pages: Settings, Pages, Deploy from a branch, `main`, `/ (root)`, Save.
2. Open `https://miguel-guerrero.github.io/midnight-clock/` in Safari.
3. Share, Add to Home Screen.
4. Tap **Turn on sound** each time you open it (iOS requires a tap), and use **Rehearse** to hear the whole countdown.

## How it keeps time

- It starts from the device clock, then compares it with a time server and corrects any error the server can prove. Servers stamp whole seconds, so it asks repeatedly around the change of second until the possible error is about the network round trip.
- Sounds are scheduled up to 2 seconds ahead on the Web Audio clock, not with timers.
- Bluetooth speakers add delay. Adjust "Speaker delay correction" to suit.

## Celebrating

"Celebrate like" New York, Madrid or Los Angeles sets the zone, background, countdown sounds and effects together. Backgrounds are off until you choose one. Pictures are chosen by UTC offset, and zones without one use the fireworks photo.

Madrid follows the Puerta del Sol pattern: four double chimes, then 12 bells from midnight, one every 3 seconds. The bell and crowd sounds are synthesized, not recordings of the real events.

## Files

- `index.html`: the whole app
- `sw.js`: offline cache. Change the `CACHE` name whenever you change a file, or installed copies keep the old version.
- `manifest.webmanifest`, `icon-*.png`: Home Screen name and icons

To run it locally: `python3 -m http.server`, then open `http://localhost:8000`.

- `backgrounds/`: city pictures, named by UTC offset. [How to add one](backgrounds/README.md)
- `media/`: sounds
- `tools/make_sounds.py`: regenerates the synthesized sounds

## Credits

- `backgrounds/UTC-05.jpg`: [Times Square at night, New York City, October 2024 (2)](https://commons.wikimedia.org/wiki/File:Times_Square_at_night,_New_York_City,_October_2024_(2).jpg) by NevinThompson, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0), cropped and resized
- `backgrounds/UTC+01.jpg`: [Puerta del Sol (Madrid) 13](https://commons.wikimedia.org/wiki/File:Puerta_del_Sol_(Madrid)_13.jpg) by Clarence Chiang, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0), cropped and resized
- `backgrounds/UTC-08.jpg`: [Los Angeles skyline](https://commons.wikimedia.org/wiki/File:Los_Angeles_skyline.JPG) by Eino Mustonen, [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), cropped and resized
- `backgrounds/default.jpg`: [Fireworks 5 (5336915646)](https://commons.wikimedia.org/wiki/File:Fireworks_5_(5336915646).jpg) by Tony Hisgett from Birmingham, UK, [CC BY 2.0](https://creativecommons.org/licenses/by/2.0), cropped and resized
- `media/clap.mp3` and `media/cheer.mp3` (layered): [Clapping hurray](https://commons.wikimedia.org/wiki/File:Clapping_hurray.ogg) by starlite, public domain
- Crowd voices were made with [Kokoro](https://github.com/hexgrad/kokoro) (Apache-2.0)
