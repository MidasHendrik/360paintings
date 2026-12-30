# 360 paintings

Paintings you can walk into. The big screen shows the gallery; a phone scans the QR code, scrolls through the paintings and walks through them with two thumbs. A keyboard and mouse work too.

| Painting | Made of |
|---|---|
| Van Gogh, *A Wheatfield, with Cypresses* (1889) | brush strokes that flow along the painted directions |
| Seurat, *Bathers at Asnières* (1884) | dots that change colour |

```
npm install
npm run dev      # http://localhost:8123, phones on the same network use the address of the computer
npm test         # plays everything with a simulated phone; needs Python and Playwright
npm run build    # writes public/, which is what Vercel publishes: commit it
```

- `src/paintings.js` the list in the gallery
- `src/worlds/` one file per painting, with its sky map made from the painting by `tools/extract_sky.py`
- `src/engine.js` the paint engine: marks, ground, sky, wind, movement
- `src/remote.js`, `src/phone.*`, `src/link.js`, `lib/relay.js`, `api/ws.js` the phone and its connection. Nothing is stored
- `tools/measure.py` compares a world with its painting and measures movement
- `LESSONS.md` what was learned

Keys: W A S D walk, mouse look, P painter's spot, L more or less movement, M sound, Q quality, Esc gallery.

The two paintings are in the public domain. The Van Gogh photo is from The Met (open access), the Seurat photo from Wikimedia Commons. Typeface: Young Serif, SIL Open Font License.
