# 360 paintings

Paintings you can walk into. The big screen shows the gallery; a phone scans the QR code, swipes through the paintings and walks through them with two thumbs. A keyboard and mouse work too.

| Painting | Made of |
|---|---|
| Van Gogh, *A Wheatfield, with Cypresses* (1889) | brush strokes that flow along the painted directions |
| Van Gogh, *Irises* (1890) | petals with a dark contour, a bouquet as big as a tree, the lost pink of the wall behind you |
| Seurat, *Bathers at Asnières* (1884) | dots that change colour |
| Seurat, *A Sunday on La Grande Jatte* (1884) | 45 figures, animals and boats cut out, given volume and covered with dots in their own paint |
| Seurat, *Le Bec du Hoc, Grandcamp* (1885) | dashes on the sea, criss-cross dabs on land; the headland rebuilt from its contours |
| Rousseau, *The Dream* (1910) | no visible marks: thousands of smooth leaves with a light edge; behind you the Paris hothouse where he painted it |
| Caillebotte, *Paris Street; Rainy Day* (1877) | the painting taken apart: his own paint on the houses and the wet cobbles, his figures cut out and walking |
| Hokusai, *The Great Wave* (about 1831) | the woodcut in layers, every layer with its own distance; the sea beyond the frame in the same four inks |
| Kandinsky, *Composition 8* (1923) | 22 circles as spheres whose rings always face you, lines as beams, chequered towers as blocks at different depths |
| *The House That Closes Once* (own design, 2026) | an impossible building: three figures, each closed from one marked spot in the square; drawn in hatching. Not a work by M.C. Escher |

```
npm install
npm run dev      # http://localhost:8123, phones on the same network use the address of the computer
npm test         # plays everything with a simulated phone; needs Python and Playwright
npm run build    # writes public/, which is what Vercel publishes: commit it
```

- `src/paintings.js` the list in the gallery
- `src/worlds/` one file per painting, with its sky map made from the painting by `tools/extract_sky.py`
- `src/engine.js` the paint engine: marks, ground, sky, wind, movement
- `src/remote.js`, `src/phone.*`, `src/link.js`, `lib/relay.js`, `api/ws.js` the phone and its connection. Nothing is stored: no accounts, no cookies, no statistics, no outside servers
- `tools/align.py`, `tools/trace.py`, `tools/intro.py` make the first view equal to the original; `tools/cost.py` shows what costs drawing time
- `tools/measure.py` compares a world with its painting and measures movement
- `LESSONS.md` what was learned

Keys: W A S D walk, mouse look, P painter's spot, L more or less movement, M sound, Q quality, Esc gallery.

The paintings are in the public domain. Photos: both Van Goghs The Met (open access), Bathers at Asnières Wikimedia Commons, Le Bec du Hoc by Sailko (Wikimedia Commons, CC BY 3.0, cropped and straightened), The Dream The Yorck Project (public domain), Paris Street Google Art Project (public domain), The Great Wave Library of Congress (public domain), La Grande Jatte Art Institute of Chicago (public domain), Composition 8 Wikimedia Commons (public domain in the EU since 2015). Typeface: Young Serif, SIL Open Font License.
