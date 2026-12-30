# Lessons

interview | grilling | 2026-12-30 | 1 round | useful: ? | tiring: ? | missing: how much should move, and which screen and controls

## What was tried, and what happened

Movement is measured in pixels per second on a picture 800 high (`tools/measure.py move`), likeness as the colour difference per area (`tools/measure.py like`, lower is closer).

| Experiment | Result | Kept |
|---|---|---|
| Sky strokes that shift a little in place | 3 to 4 px/s: reads as a still picture | No |
| Strokes that follow the direction map of the real painting and are painted anew every 5 to 9 seconds | 8 to 15 px/s, composition stays recognisable | Yes |
| The same, but every stroke travels 6 degrees or more | Colours carried too far, clouds dissolve | No: about 3.5 degrees |
| Sky colours taken straight from the photo | Grey and flat: a photo holds averages | No |
| Photo colours snapped to a palette of about 18 pure colours | Clear shapes again | Yes |
| One wind for everything (gusts that travel) | Wheat, trees and flowers react one after the other | Yes |
| Seurat: dots that stay in place and change colour, size and share of light | 0 to 0.8 px/s became 0.2 to 6, with colour change everywhere | Yes |
| Smoke in the map and in the animation | Twice as dark | Only one of the two |
| Strong relief and streaks per mark | Neighbouring marks 2 to 4 times too different | Reduced |

## Bugs that cost time

- The scroll message used the same field name as the joystick message. Give every message type its own field.
- Simulated swipes do not scroll in the test browser. Test with wheel events and try swiping on a real phone.
- The drawing area let the page shine through the edges of every mark: thin outlines, too much contrast. Ask for a drawing area without transparency. This was the largest single gain in likeness for Seurat.
- Cleaning up one part erased data shared with others, but only the part drawn last went missing, and only on a real graphics chip. Detach shared data before cleaning up.
- Test on the real computer early. Apple M1, 1440 x 900: Seurat took 45 ms per picture, after fewer and slightly larger dots 16 ms (60 per second). Van Gogh 16 ms from the start.
