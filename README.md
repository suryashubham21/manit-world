# MANIT World

**Walk in now: https://suryashubham21.github.io/manit-world/**

A walkable 3D world of the MANIT Bhopal campus that opens in a browser. No app, no account. I studied architecture there (B.Arch, 2020–2025) and wanted people to be able to feel the campus, not just look at a map of it.

![The Main Building, seen from the front lawn](preview.jpg)

| | |
|---|---|
| ![Main road with the painted stone wall](docs/main-road.jpg) | ![Sunset at the lake](docs/lake-sunset.jpg) |
| ![Riding a motorbike near the cafe](docs/motorbike.jpg) | ![Evening from a hostel rooftop](docs/rooftop-sunset.jpg) |

## What you can do

- **Go anywhere:** the main gate, Main Building, departments, Lecture Hall Complex, library, hostels, sports complex, open-air theatre and the lake, on the real plan and real slopes of the site
- **Get around:** walk, cycle, take a scooter, motorbike or car, give a friend a lift, book a cab or catch the campus e-bus
- **Live a college day:** sit in a lecture or a design studio, eat in the mess, study in the library, work on a lathe
- **Do the things we actually did:** midnight Maggi, proxy attendance, submission rush, jury and viva, antakshari on the roof, batch photo, Holi, Garba night, Diwali at the lake
- **Talk to people**, change the time of day and weather, and take pictures in photo mode

## Controls

| Key | Does | Key | Does |
|---|---|---|---|
| W A S D | Move | B | Cycle, bike, car |
| Shift | Run | C | Book a cab |
| Space | Jump | M | Map |
| Drag | Look around | P | Photo mode |
| E | Use, sit, talk | Esc | Settings |

Best on a laptop with Chrome or Edge. The first opening loads up to about 30 MB. If it feels slow, lower the picture quality in Settings.

Three features are switched off in this public version: live answers to words you type yourself, speaking into the microphone, and walking with friends online.

## How it's built

Plain JavaScript modules and [three.js](https://threejs.org), with no build step.

| Folder | What is in it |
|---|---|
| `js/buildings/` | Every building, drawn in code from its real footprint |
| `js/env/` | Ground, roads, trees, sky and weather |
| `js/life/` | People, vehicles, games, food and college activities |
| `js/ui/` | Map, menus, photo mode and sound |
| `js/core/` | The engine and the drawing tools behind the buildings |
| `data/`, `tex/` | Campus plan, ground heights, people, surfaces |

## Run it on your computer

Browsers block 3D files opened straight from disk, so use a small local server:

```bash
git clone https://github.com/suryashubham21/manit-world
cd manit-world
python -m http.server 8000
```

Then open http://localhost:8000.

## Credits

| Part | Made by |
|---|---|
| Concept, direction, campus knowledge, reference photos and review | **Shubham Suryawanshi** |
| Code | Written with **Claude** (Anthropic) to my brief, through many rounds of feedback |
| Campus plan | © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, ODbL 1.0. Files in `data/` derived from it are under the same licence |
| Ground heights | AWS Terrain Tiles (Mapzen Terrarium; SRTM and other open sources) |
| 3D engine | three.js, MIT licence (`vendor/THREE_LICENSE.txt`) |
| People and their movements | Microsoft Rocketbox, MIT licence |
| Leaves, bark, ground and wall surfaces | Open-licence photographs, listed in [CREDITS.md](CREDITS.md) |

Buildings were modelled by eye from reference photographs, none of which are included.

© 2026 Shubham Suryawanshi. All rights reserved, except the parts above that come under their own licences. This is an independent project, not an official MANIT website. All people in it are fictional.
