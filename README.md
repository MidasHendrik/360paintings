# 360 paintings

Paintings you can walk into. The big screen shows the gallery; a phone scans the QR code, swipes through the paintings and walks through them with two thumbs. A keyboard and mouse work too.

| Painting | Made of |
|---|---|
| Van Gogh, *A Wheatfield, with Cypresses* (1889) | his own sky, hills and strokes on every side; a small world with a whole picture in every direction: farm with flower garden, orchard in blossom, harvest, olive grove, irises |
| Van Gogh, *Irises* (1890) | life size on a table in a room: the bouquet cut along his own contours into 386 petals and leaves, the lost pink of the wall behind you |
| Van Gogh, *Sunflowers* (1888) | life size in Gauguin's room in the Yellow House: every painted flower a bent sheet of his own paint, whole sunflowers behind it and on the far side, the vase unrolled |
| Seurat, *Bathers at Asnières* (1884) | nothing of the painting is used in the world: everybody is a real 3D person (`tools/people/`) with digital paint made on the model itself (`src/skin.js`) in colours measured per material; grass, water, leaves and sky are strokes from measured colour cards; bridge, factories, ferry, dog and clothes built part by part; behind the painter the whole meadow with others who spend the afternoon there |
| Seurat, *A Sunday on La Grande Jatte* (1884) | nothing of the painting is used in the world: thirty people, each a real 3D person with cut and draped clothes, in the pose of the painting (`tools/people/cast_jatte.py`), with the monkey, the dogs, the fan, the flowers and the boats built part by part; every stroke on lawn, leaves and river is a small bundle of touches in measured colours, now and then one in the opposite colour; the island goes on all round, with others who walk and sit there |
| Seurat, *Le Bec du Hoc, Grandcamp* (1885) | dashes on the sea, criss-cross dabs on land; the headland rebuilt from 47 measured points, paint from the painting; behind the painter a meadow, a farm and someone else at his easel |
| Lemmen, *The Beach at Heist* (1891) | every dot takes its colour from a dot in the painting: inside the frame from the same place, elsewhere from a place where the same thing is painted |
| Hokusai, *The Great Wave* (about 1831) | every wave as a body with its own cross section, foam made of claws, one dark line around everything; the sea around after his other prints |
| Kandinsky, *Composition 8* (1923) | 22 circles as spheres whose rings always face you, lines as beams, chequered towers as blocks at different depths |
| Franz Marc, *Grazing Horses IV (The Red Horses)* (1911) | anatomically real horses (`tools/horse/`), their pose solved from the painting; no picture on anything: broad digital brush strokes (`src/brush.js`) that lie fixed on coats, hills, meadow and sky and take their colour from cards measured in the painting; blue horses, a yellow cow and deer behind you |
| Edvard Munch, *The Scream* (1893) | sky, fjord and land are his own paint on real ground, flowing along his strokes; the bridge rebuilt from his perspective; the figure as a body you can walk round; behind you a moon over the water, girls at the railing, somebody alone on the beach |
| Van Gogh, *Wheatfield with Crows* (1890) | his forty-seven crows, each in its own place, as real birds of black strokes that take off, circle, land and fly up when you come near; the sky all round from his own paint; every stroke of wheat and path coloured from its place in the painting. Turn round and two other paintings of the same summer lie on the ground: *The Church at Auvers*, a whole building to walk round, and *Wheatfield under Thunderclouds* |
| Vermeer, *The Milkmaid* (about 1660) | the woman as a real body: bones, face, hands and clothes fitted to the painting, daylight worked out for her kitchen, his own paint on everything he could see (`tools/maid/`); behind you the hearth, a yard with washing and hens, and a canal in Delft |
| MidasHendrik, *Hands of Fire* | nine hands of see-through fire in a black void: a hand with true proportions fitted to every painted one, threads of fire along every finger; seven move slowly, two are in pain; the loose flames stay dark and wild |

```
npm install
npm run dev      # http://localhost:8123, phones on the same network use the address of the computer
npm test         # plays everything with a simulated phone; needs Python and Playwright
npm run build    # writes public/, which is what Vercel publishes: commit it
```

- `src/paintings.js` the list in the gallery
- `src/worlds/` one file per painting, with its sky map made from the painting by `tools/extract_sky.py`
- `src/room.js` what rooms are made of: blocks, bars, turned things, canvases
- `src/worlds/hands.js` fire: the skin of a moving hand drawn 18 times, each time further out and eaten away more, added up in a buffer of its own
- `src/engine.js` the paint engine: marks, ground, sky, wind, movement
- `src/remote.js`, `src/phone.*`, `src/link.js`, `lib/relay.js`, `api/ws.js` the phone and its connection. Nothing is stored: no accounts, no cookies, no statistics, no outside servers
- `tools/fit_hands.py` fits real hands to the painted ones, `tools/smooth_hands.py` checks that they move smoothly
- `tools/align.py`, `tools/trace.py`, `tools/intro.py` make the first view equal to the original; `tools/cost.py` shows what costs drawing time
- `tools/stage_crows.py` takes the Wheatfield with Crows apart: the birds and their wings, the painting without birds, the sky all round, the ground of three paintings under each other
- `src/crowbird.js` the crows, `src/church.js` a building from one painting, `src/vincent.js` plants, cottages, hay and people for worlds of Van Gogh
- `tools/maid/` builds the Milkmaid and her house: body, face, pose, hands, clothes, room, light, paint (order in `tools/maid/README.md`)
- `tools/measure.py` compares a world with its painting and measures movement
- `LESSONS.md` what was learned

Keys: W A S D walk, mouse look, P painter's spot, L more or less movement, M sound, Q quality, Esc gallery.

*Hands of Fire* is own work of the maker of this gallery, all rights reserved. The other paintings are in the public domain. Photos: The Milkmaid Google Art Project (Rijksmuseum, public domain), Wheatfield with Crows and Wheatfield under Thunderclouds Van Gogh Museum (public domain), The Church at Auvers (Musée d'Orsay, public domain), Wheatfield and Irises The Met (open access), Sunflowers The National Gallery, London (via Wikimedia Commons, public domain), The Harvest Van Gogh Museum and the Munich Sunflowers The Yorck Project (both via Wikimedia Commons, public domain), Bathers at Asnières Wikimedia Commons, Le Bec du Hoc by Sailko (Wikimedia Commons, CC BY 3.0, cropped and straightened), The Dream The Yorck Project (public domain), Paris Street Google Art Project (public domain), The Great Wave Library of Congress (public domain), La Grande Jatte Art Institute of Chicago (public domain), Composition 8 Wikimedia Commons (public domain in the EU since 2015). Typeface: Young Serif, SIL Open Font License.

## People

`tools/people/` builds them: a body from MakeHuman (CC0) posed on joints read in the painting, clothes, shoes and hair from the MakeHuman asset packs (CC0) or own patterns, put on the standing body, bent together with it and settled with Blender's cloth simulation, then packed with their light and colour cards for `src/skin.js`. The order (dress the unposed body first) follows the public skill `blender-clothing` of EL4CTEO/blender-skills (MIT).
