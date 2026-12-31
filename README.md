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

## Files

- `index.html`: the whole app
- `sw.js`: offline cache. Change the `CACHE` name whenever you change a file, or installed copies keep the old version.
- `manifest.webmanifest`, `icon-*.png`: Home Screen name and icons

To run it locally: `python3 -m http.server`, then open `http://localhost:8000`.
