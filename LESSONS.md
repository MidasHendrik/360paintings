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
| First view: own strokes only | 40 to 85 pixels off, seen only when laid over each other | No |
| First view: move objects, then a correction field from landmarks | Fits; must not bend water, sky or a flat table | Yes |
| First view: project the original from the painter's spot | First picture is the original; right for dots and smooth paint, mush for contours | Yes, per style |
| First view: strokes traced from the original | Right for visible strokes; Rousseau turns into an oil sketch | Van Gogh only |
| Projection from every angle | Smears from the side, blurry from close by | No: hand over by angle and distance |
| Irises: long strokes on small petals | Shredded paper | No: short strokes, one tone per petal, contour on top |
| Rousseau: light painted per leaf, calculated, or flat | Difference 13.6, 14.4, 13.2. Flat scores best but looks like cut paper | Painted |
| Rousseau: picture fixed to swaying leaves | 4 to 18 px/s, but torn and doubled outlines | No |
| Rousseau: one wind field through the picture, still zones for people | 2 to 4 px/s, nothing tears | Yes |

## Bugs that cost time


- The scroll message used the same field name as the joystick message. Give every message type its own field.
- Simulated swipes do not scroll in the test browser. Test with wheel events and try swiping on a real phone.
- The drawing area let the page shine through the edges of every mark: thin outlines, too much contrast. Ask for a drawing area without transparency. This was the largest single gain in likeness for Seurat.
- Cleaning up one part erased data shared with others, but only the part drawn last went missing, and only on a real graphics chip. Detach shared data before cleaning up.
- Test on the real computer early. Apple M1, 1440 x 900: Seurat took 45 ms per picture, after fewer and slightly larger dots 16 ms (60 per second). Van Gogh 16 ms from the start.
- An overlay was made with another crop of the photo than the gallery uses: everything traced was shifted. Use one picture for everything.
- Haze was added to strokes that already had the painter's haze.
- With four paintings a fast swipe skipped one: remember where the finger started.
- The number of corners costs time, not the number of pixels. Fewer corners per stroke, blocks for large groups, real heights for ground pieces: Le Bec du Hoc from 52 to under 30 ms at 2048 x 1536.
