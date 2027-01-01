# Lessons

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
| Caillebotte, Hokusai, Kandinsky: own engines for smooth and flat pictures, layers on the line of sight | First view 0.5 to 0.6 / 0.7 to 0.9 / 1.3 to 1.9 | Yes |
| La Grande Jatte: figures as cut-outs with own dots | Hollow from the side until the sides were closed and dotted | Yes, with sides |
| La Grande Jatte: palette guessed | Too saturated | No: measured by grouping the pixels |
| La Grande Jatte: largest scan | Too dark | No: evenly lit museum scan |
| Hokusai: sea as a plain surface | Stuck out over the printed lines | No: surface through control points, checked for overlap |
| Kandinsky: circles as real balls | Stretched at the edge of the view | No: balls flattened sideways |
| Impossible building: one width for all beams | Ends do not meet | No: width grows with the distance |
| Impossible building: spacing of lines in metres | Grey far away, thick bars close by | No: spacing chosen per pixel |
| Impossible building: triangle with an extra return beam | Overlaps itself, unreadable | No: three beams |
| Seurat, Bathers: projection kept while walking | Dark water around the figures became bands across the river; seen at once two steps to the left | No: only during the entrance |
| Seurat, Bathers: correction field | Bridge and straw hat bent from the side | No: objects moved themselves |
| Seurat, Bathers: colours chosen by eye | Average strength 16.9 against 11.6 | No: measured per part, now 12.1 against 12.3 |
| Caillebotte: people and carriage as thick sheets from the front | Good from the spot; blocks and slabs from the side at 1 to 2 metres | No for anything a visitor can walk round |
| Caillebotte: 3D bodies with the painted front laid on them | Outline and picture right from the spot, real body from the side | Yes |
| Caillebotte: painted face from every angle | Slid over the head, second moustache | No: hands over within about 17 degrees |
| Caillebotte: models with plain light | Plastic | No: patches of tone and strokes that follow the form |
| Van Gogh: traced strokes in front, invented ones elsewhere | Painting ends at its own edge two steps to the side | No |
| Van Gogh: sky continued with pieces of the painting, joined by graph cut | One sky all round, his own hand | Yes, for everything far away |
| Van Gogh: outline blown up to a body, traced strokes around it | Right from the spot, sound from the back | Yes |
| Van Gogh: wheat with its foot on the painted line | Hides hedge and olive | No: the line is the top of the crop |
| Irises: visitor as small as an insect on the table | Surprising, but not what a still life asks for | No: life size in a room |
| Irises: painting cut along the dark lines into 386 bent petals | First view exact, real depth | Yes, for the front |
| Irises: the same pieces copied to the sides and the back | Shredded paper from the side | No |
| Irises: modelled flowers painted with his petals, behind and around | Iris from every side | Yes |
| Irises: wall and table joined from his paint in a grid | Squares stay visible | No: loose ragged patches |
| Testing with stills from the spot | Missed all of the above | No: film the visitor's route |
| Hokusai, first version: the print cut into sheets with depth | First view close to the print; paper from the side, the same wave copied around | No |
| Hokusai: the outline of the wave used as its cross section, swept along the crest | Hollow you can stand in, back, lip and crest from every side | Yes |
| Hokusai: every claw of foam a small 3D shape, set where the foam ends and pointing the way the water falls | His foam from every angle | Yes. Simpler ones past 16 m, none past 62 m |
| Hokusai: drops as a pattern on the surface | Stretched to stripes where the wave bends | No: loose flat drops, always round |
| Hokusai: dark line drawn where the surface turns away | Broken and of changing width | No: a second, slightly larger dark shell with a width in pixels |
| Hokusai: backs, birds, ring wave, rock and boats after his other prints | Something of his in every direction | Yes |
| Marc: every joint of the horses placed in the painting, with a distance | Bodies fell on the painted ones at the first attempt | Yes |
| Marc: his paint laid on the body without checking what stood in front | The white blaze a second time on the shoulder | No: a depth picture from the spot decides who owns the paint |
| Marc: only own paint, no projection | 10 of 18 parts off, head without a face | Used for everything he could not see; the front keeps his paint (2 of 18 off) |
| Marc: painting mirrored beyond its edge | Good at the spot, a reflection in water from close by | Only at the spot, hardly at the bottom |
| Walking the route without drawing (tools/walk.py) | Finds stuck places in half a minute; the film took ten | Yes, before every film |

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
- Ten names in the menu pushed "Step inside" off the screen on phones held sideways and cut the QR code at 1920 x 1000. Check the menu at 667 x 375, 844 x 390, 390 x 844, 1280 x 640 and 1920 x 1000 after every new painting.
- A push in the same command as the test went out although the test had stopped. Test first, read the result, then push.
- Mirrored copies turn their triangles inside out and the outline shell covers the shape. Mirror the shape itself, not its place.
- The film drew three pictures for every one it kept. Move the world in small steps, draw only the last.
- A test on a frozen copy of the build lets the next work go on. Copy the test server too, and read the log for errors, not only for the word DONE.
- Things behind the visitor were drawn all the time. Give every object a boundary and let it drop out of view: 910,000 to 550,000 triangles with the same picture.


## Sunflowers (Van Gogh)

| Experiment | Result | Kept |
|---|---|---|
| Cutting between the petals, as in Irises | 530 scraps: here petals lie wet over each other without a dark line | No |
| One sheet per flower, petals bent in depth by a smooth field | Holds together from the side, petal tips stay free | Yes |
| Hidden parts tested against the outline only | Petals came through the painted sheets | No |
| Hidden parts tested against a depth map of the sheets | Nothing comes through | Yes |
| Vase: his paint thrown on from the front, mirrored at the back | Smears and a seam at the sides | No |
| Vase unrolled into one strip: his front, joined glaze and clay for the rest, contour drawn by the shader | Sound all round, name and highlight only in front | Yes |
| Long florets on the hidden heads | Thistles | No: short, broad and one and a half times as many |
| Second round: florets that stand up from the painted heads, each corner with the paint of its own place in the picture | Fur from every side, the first view does not change | Yes |
| Second round: relief read from the light and dark of the paint itself | Ridges catch the window light while walking | Yes |
| Wall and table in arbitrary scale | Strokes three times too coarse next to the painting | No: the scale of the painting at that distance |
| His real wall behind the bouquet, holes filled | Flower paint leaked onto it as brown ghosts: the noise on the edge also opened the mask | Only noise that makes the hole larger, and mask the vase and stray petal tips too |
| New things on the floor | A paint box stood on the starting point and nobody could move | Run tools/walk.py after every new object |

## Lemmen, The Beach at Heist
- Colour straight from the painting beats palettes for dot painting. The ground and the sky hold a map that says for every place where in the painting its paint comes from (`ink` in `World.field`, `uInk` in the sky). First view after the entrance: 20 of 21 colour areas within the limits.
- Remove the objects from that source first (`tools/ink_lemmen.py`), otherwise the boat stays behind as a stain on the sand.
- Beyond the frame the picture is mirrored. Mirrored exactly it shows as an arch in the sky; letting one side run on more slowly solves it.
- Sky dots that drift far with the colour of their birthplace wipe out fine shapes (the fingers of the cloud). Keep the drift under about one dot and a half.
- Marks on models: watch the `max` of a batch. Large flat faces go bare when the limit is reached, small parts do not, so it looks like a fault in the normals.
- Things that travel now get their detail from where they are, not from where they were made.

## Seurat, third time: all three worlds built again
| Experiment | Result | Kept |
|---|---|---|
| Figures cut from the painting and blown up | Good from the front, bottles without a neck from behind | No |
| Bodies from measurements: every joint a place in the picture, a distance and metres towards the painter (`src/figs.js`) | Falls into place at the spot, sound from every side | Yes |
| His paint on the front, modelled paint behind, hard border | A seam down the middle of every face and coat | No: let the share of his paint fall with the angle, `smooth(.1, .5, facing)` |
| Colour of sides and backs looked up at the same height | Bands: a hand, a string or someone in front of the coat colours the whole back | Only from places that belong to the figure itself, away from its edge; for skirts one clean column of the painting |
| His paint wherever the outline of the figure says so | Light specks along the edges | 5 to 11 pixels inside the outline, and only if it resembles the modelled colour |
| Ground outside the picture: a random place of the same kind | Squares, one per cell of the map | Out of nine tries the one closest to the average of that kind and height |
| Far water with the paint of its own place | Streaks towards the painter's spot, seen from the side | Scatter the place more with distance, up to 16 pixels |
| Large sea from a height, one map of 130 m | Beyond it cells of 20 m, light on the water gone | Near map 220 m, and further away a wide scatter per dot |
| A cliff wall that also bends inwards | The coarse ground showed through as bare patches | The wall never behind the edge of the ground |
| People who walk a fixed round | They walk straight through the visitor | They wait when he is near (`w.visitor`) |
- The old photo of the Bec du Hoc had been stretched 5 percent. Check width against height with the size of the canvas before measuring anything.
- A photo of the whole frame by a visitor of the museum gave twice the detail of the best cropped scan.
- Film with `QUAL=0`: same pictures, two to three times as fast.

## Franz Marc, The Red Horses: drawing time
- Work out first whose paint a place gets, and only then the paint itself. Most of the first view is the painter's own, so the other half of the work can be skipped.
- Ground seen from above needs the brushwork texture once, not from three sides.
- A play test that only just misses its limit is a message about the drawing time. Do not repeat it until it passes.
- Two sessions worked on the same project. Fetch before the push, keep both sides, build again and test the combined version.

## Franz Marc, The Red Horses: second round on the horses
- The first horses matched the painting and were still balloons from the side. A match at the painter's spot says nothing about the other seven directions.
- Real anatomy decided it: skull with cheek, eye socket, nostril and mouth, shoulder blade, forearm, knee, cannon bone with tendons, fetlock, hoof, buttock and hamstrings. Judged in plain clay before any paint.
- Joints first, outline second: with the joints right, the skin only had to move 2 cm on average to reach the painted outline (overlap 0.83 to 0.95). With the joints wrong, the same step crumpled the head.
- Made once on the computer, sent as a file (4 MB for three red horses, two blue ones and the cow). The browser only unpacks.
- His skin colour does not belong on their hair, nor his tail on the rump: compare the painted colour with the colour of the part before laying it on.
- Thin slits (mouth, ears) and thin tips fray when they are thinner than the grid. Make them wider and shallower, or paint them.

## Hands of Fire: hands that are flames
- Three ways compared. Opaque brush marks on a body: hair, and later solid flesh. The painting on a smooth body: clear hands, but human. The skin of the hand 18 times over, each layer further out and eaten away more by rising noise: real fire you look through. The last one won.
- Judge the skeleton first in plain grey from four sides (tools/turn_hands.py shows the painted version). Joints get their place in the picture and a distance each; then the first view stays right.
- See-through things need no sorting when everything is added up in two buffers and nearer fire weighs more.
- A flame has a bright torn wall and a dark heart. A closed bright outline looks like glass.
- Layers seen on their edge add up to stripes. Fade a layer where you see it on its edge, and let separate tongues make the height.
- Thin fire must be red, or pale paint turns grey-green against black.
- Tongues only from the outline as the visitor sees it: in front of a hand they hide the fingers.
- Follow the fingertips in numbers (tools/smooth_hands.py). A cramp of .16 s gave 12 m/s and jerked; .55 s with a soft start still reads as pain.
- Colours at rest: strength was 40% above the painting. Down to the exact pigment the fire went pink and cold, so it stays a little above.
- Joints read straight from the picture gave prongs on an arm. A hand with true proportions, fitted to those joints by least squares (tools/fit_hands.py), stays within 3 to 9 pixels at the fingertips and is a hand from every side.
- Every finger gets its own mesh, or fingers that touch grow webs.
- Hands disappear behind their own fire. The innermost layer stays on the skin and carries the form (light on ridges, dark between fingers), higher layers show only at the outline.
- Noise that rises makes blotches. Threads measured from the axis of each finger draw the finger.
- One rule in the last step keeps all fire warm: green at most a share of red, blue at most a share of green, less when dim.
- A tall painting starts too far away when it has to fit the screen. `view` in what a world returns (and in paintings.js) is a narrower start view; `glide` carries the visitor in until he moves himself.

## Munch, The Scream
- The perspective of the bridge is exact: all three rails keep one height, all the way. Measure the lines first; a painting that looks wild can be strict underneath.
- At 1.9 m one pixel of the painting is one millimetre of the figure. Then a body can be built directly in the pixels of the picture.
- Three ways for the figure: loose strokes on a body (fur, the hands disappear), smooth body with only his colours (looks like plastic), smooth body with his paint, dry lines along the height and a dark contour drawn by the shader. The last one won, for everybody else in the world too.
- Sky, water and land as one material that throws the picture from the painter's spot onto real ground, with the paint flowing along measured stroke directions. 23 of 24 colour areas right, with about 20 drawing calls.
- A mirrored sky shows a fold. Better: the left edge follows on the right edge, with the heights of the bands matched in numbers (dynamic time warping), four times round.
- Where a person stood, the background was filled in darker: one step to the side and there was a stain in his shape. Take the tone of the paint around it, and let darkness belong to the place, not to the picture.
- The picture format throws away colour under fully transparent places. Keep a little opacity.
- A shortcut in a distance shape (skip when far from the palm) cut off the fingertips.
- Everything outside the frame came in at once during the entrance, because its distance to the frame was one fixed number. Use the angle.
- People who walk a fixed line walk through the visitor. Let them step aside.
- The scan is a 1200 x 1528 reproduction; the museum's own (6703 x 8322) could not be reached. The colours follow that reproduction. Replace it when possible: tools/stage_munch.py does the rest.

## Franz Marc, The Red Horses: third round, one real horse in three poses
- The second horses had muscles and a face, and still looked warped when walking round them: humped croup, pillar necks. Cause: every joint was placed by eye on the painting, so bones had any length the picture suggested, and then the skin was bent to the painted outline.
- Now there is one horse with the measures of a real one (`tools/horse/skeleton.mjs`: height = length = 2.5 heads, croup as high as the withers, chest just under half the height). Judge that one first, standing square, in clay. Everything wrong there comes back in every pose.
- The pose is solved, not drawn (`solve.mjs`): bones keep their length, joints turn within what a horse can, hooves stand on the land, and the joints have to come as close as possible to the painted ones. Left over: 2 to 5 cm on average. Bones that do not fit show where the painter bent the truth.
- The body never moves towards the painted outline any more. Only his paint shifts a little to lie on the right place. At his own spot you see his paint; two steps on the horse has its own paint on all sides, so no painted line or mane ends up on the wrong place.
- The same skeleton gives the blue horses, the cow and the deer: another pose, other measures, horns, an udder.
- A muscle as a chain of short pieces leaves ripples; one smooth spindle does not. Volumes that stop with a flat end inside the body show as rings: let them taper.
- Draw the eye as an eye (pupil lying flat, brown around it, small light). A black ball looks like a toy.

## Van Gogh, A Wheatfield, with Cypresses: a smaller world, a whole picture in every direction
- The world was 50 metres in radius. Every stroke was fine, and still the other directions looked poor: empty grass in front, small things on a flat horizon. Not the detail was missing but the layers.
- His picture has five of them: something at your feet, a field with a clear direction, a dark hedge with bushes of different shapes, one tall group, hills above it. Every direction now gets these five, with its own subject: farm and flower garden, blossoming orchard, harvest, olives, irises, wheat.
- From 50 to 21.5 metres. Things stand at 5 to 20 metres instead of 20 to 45, so they are two or three times as large on the screen with the same number of strokes.
- The land climbs about a metre towards the edge. Fields then stand up like in the painting, and nobody sees the end of the world.
- The edge itself is three rows of his own bushes and trees, painted only on the inside.
- Hills cut out of a painting have holes where trees stood in front. Carry on the line of the top, fill the body from a clean part of the same range, and let neighbours overlap by half; otherwise there are sharp notches between them.
- A tree in blossom needs a block as wide as its crown, or the visitor walks with his face through the strokes.
- Lines made of strokes must overlap well, or a corner of a house becomes a dashed line from close by.
- A saved skill can hold at most 200 files. Leave out results of scripts and tools no world uses any more.

## Vermeer, The Milkmaid
- A person who looks real in the painting needs a real body first. A free body with bones and 1258 measured shapes (MakeHuman, CC0) was fitted by least squares: the face to points read in her face, the pose to joints in the picture and to real lengths of bones, both hands to the picture and to the skin of the jug at once. Nothing of it was modelled by eye, and it is right from every side.
- Clothes over that body: cloth under tension is the body made hollow-free (a closing of its distance), loose cloth is hung by a cloth simulation, folds are read from light and dark in the painting.
- Judge her in clay, from eight directions, before any paint. Then lay the outline of the model over the painting in one colour: that showed every mistake of a centimetre.
- Each piece of clothing takes only its own paint. Beyond the painted edge the paint goes on as in a mirror, so that brush and weave do not stop. That removed every halo.
- Cast shadows and dark edges are paint that belongs to the spot: the shadow of the cap on her shoulder and the dark wall behind her had to go. The bare wall is worked out as a soft sheet stretched between what he painted round her.
- Daylight is worked out once (Blender, the window as the only lamp, five bounces) and stored in the sheets. The world itself draws no light, about fifteen drawing calls.
- White walls are not grey in the shade. Measured: from 10 to 17 in strength, hue 82 to 96, strongest at half light. Every wall of the house follows that line.
- Pale cracks in dark paint glitter as soon as the picture is scaled down. Take them out before the paint goes on.
- His vanishing point is left of the middle. The lens moves sideways (`shiftx`) as well as up, and both let go as the visitor walks off.
- Faults that only a look from the far side shows: surfaces wound the wrong way (black), one material for a whole row of houses, slits of sky between fronts.
- The scan is 1920 x 2153, Google Art Project. The museum has one of 10 000 points high; it could not be reached.

## Van Gogh, Wheatfield with Crows

- **Three paintings in one ground.** Every stroke on the land takes its colour from a place in a painting (`ink` of `field`). Put the ground of several paintings of the same weeks under each other in one picture (`crows_ink.webp`), give each its own spot and direction, and the visitor who turns round stands in the next painting: the crows in the north, the church in the south, the green fields under thunderclouds in the west. Far stronger than own fields in measured colours: no palette to choose, no patch that belongs to nobody. 24 of 25 parts of the first view were right in colour without any tuning.
- **Shape the land so that the painted line of sight works**: a small world (21 metres) that climbs to a crest. The height of the crest in each direction follows from the painted skyline.
- **A building from one painting.** Trace every face as a polygon in the picture, give each corner a distance, and draw it with the picture as paint: from his spot it is exactly his church, wobbling lines included, and from the side it is a building. Cut the triangles in the picture with one over the distance running evenly, otherwise the paint slides. The far side is the near side in a mirror; the tower has four sides of its own.
- **What he did not paint gets strokes, not stretched paint.** Sides of buttresses, the back of the tower: first the edge of the picture was pulled over them, which gave violet smears. Plain faces covered with strokes in measured colours of the same church look like his. Faces he saw from the side (few points across) get strokes on top that take their colour from the picture.
- **Crows as birds of about ninety strokes**: body, head, beak, fan tail, per wing an arm and a hand with fingers, two joints per wing. The start pose of each painted crow is read from the picture: place, width gives the distance, tilt, and the height of elbows and body above the line through both tips gives the four angles. They hang still for a moment, as painted, and then begin to move.
- Far crows turned into black hearts: strokes were made thicker to stay visible, and with raised wings body and wings ran together. Thinner least width, flatter beat, more gliding, and birds far away up to half larger, as he did himself.
- Without a place to return to, the flock drifted off and the sky was empty after twenty seconds. Three groups, each round its own place, and the near one partly follows the visitor.
- **Field strokes and traced strokes get in each other's way.** Own strokes stuck out between the traced ones in the first view. For fields the depth at which traced strokes take over must be wide (1.25 times the distance plus 1.5 metres), because wheat stands in front of the ground it is measured on.
- Traced strokes have to follow a shifted lens (horizon not in the middle), otherwise everything lies 25 to 30 points too high.
- **The side of standing wheat** is bare from far: field strokes lie on the top. Upright strokes along the edge solve it, and the dull body inside starts 80 centimetres from the edge.
- A pale whirl in the sky that the seam finder may cut becomes a cloud with a straight side. Lay such a thing on last and whole, with an edge that follows the strokes.
