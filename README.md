# little-saint-james-3d

an explorable 3d reconstruction of little saint james island that runs in the browser. built with three.js; every building, plant, texture and sound is generated in code.

**live:** https://little-saint-james.pages.dev (best on desktop, takes up to a minute to load)

## what is in it

- 26 buildings and 34 rooms, with doors that open
- terrain, coastline, sea, sky, plants and wildlife
- an island map with teleport
- generated sound and music
- a separate film rig that renders a 4k 60 fps film from the same world

## controls

| key | action |
|---|---|
| wasd | walk |
| shift | run |
| mouse | look |
| e | open and close doors |
| f | look closer |
| m | map and teleport |
| o | settings |

## run it

there is no build step. three.js loads from a cdn.

```bash
python3 -m http.server 8123 --directory app
```

then open http://localhost:8123

## structure

```
app/        the 3d world
  index.html    page, menus and styles
  data/         terrain heights and map features
  js/           world, buildings, rooms, plants, sound, player, map
film/       the film rig
  server.py     serves the world with film-only patches, records frames
  film.js       camera, light and render passes
  shots.js      every shot in the film
  score.py      writes the music
  edit.sh       joins shots and score, exports the videos
research/   photo catalogue, building tracker and the scripts behind them
```

the film rig was written for macos and needs google chrome, ffmpeg and numpy.

## sources

- 1,551 photographs in [wikimedia commons](https://commons.wikimedia.org/wiki/Category:2019_FBI_raid_on_Epstein%27s_private_island). the photographs are not in this repo; `research/catalogue.json` links to them
- map data © [openstreetmap contributors](https://www.openstreetmap.org/copyright)
- elevation: terrain tiles

## accuracy

small details are approximate. some positions, and some links between rooms, are inferred; the in-world map marks those buildings with `*`.
