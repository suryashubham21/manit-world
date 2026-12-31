# MANIT World

**Walk in now: https://suryashubham21.github.io/manit-world/**

A walkable 3D world of the MANIT Bhopal campus that opens in a browser. No app, no account. I studied architecture there (B.Arch, 2020–2025) and wanted people to be able to feel the campus, not just look at a map of it.

![The Main Building, seen from the front lawn](preview.jpg)

| | |
|---|---|
| ![Main road with the painted stone wall](docs/main-road.jpg) | ![Sunset at the lake](docs/lake-sunset.jpg) |
| ![Riding a motorbike near the cafe](docs/motorbike.jpg) | ![Evening from a hostel rooftop](docs/rooftop-sunset.jpg) |
| ![Convocation in the draped tent, with the stage live on the side screens](docs/convocation.jpg) | ![DJ night on the event ground](docs/fest-dj-night.jpg) |
| ![Garba night under a wheel of cloth and lights](docs/garba-night.jpg) | ![Diwali at the lake with diyas and fireworks](docs/diwali-lake.jpg) |

## What you can do

- **Go anywhere:** the main gate, Main Building, departments, Lecture Hall Complex, library, hostels, sports complex, open-air theatre and the lake, on the real plan and real slopes of the site
- **Get around:** walk, cycle, take a scooter, motorbike or car, give a friend a lift, book a cab or catch the campus e-bus
- **Live a college day:** sit in a lecture or a design studio, eat in the mess, study in the library, work on a lathe
- **Attend a real class:** sun and shade in the Architecture studio, bending of beams in Mechanical Engineering, with the lesson drawn on the board and questions at the end
- **Go to the big events:** walk the stage at your convocation and keep the photo, MAFFICK with a DJ night and a band you can play in, the cultural evening, Garba with four hundred dancers, Diwali at the lake
- **Walk with friends:** send an invitation link, meet on the campus, chat, dance and join the same event. The browsers connect directly, no account is needed
- **Use the phone in your hand:** a batch group that writes to you, calls from home, the timetable and your attendance
- **Design your own building:** draw a plan on the drawing board, watch the model rise with the sun moving over it, defend it before a jury that asks about your plan, then walk inside it at real size in the Architecture court
- **Make Room 112 your own:** posters (also your own photos), wall colour, fairy lights, bedsheet, a tidy or honest table, and Aditya, the roommate
- **Send a postcard:** stand anywhere, write a line and share a link that puts your friend on the same spot at the same hour
- **Do the things we actually did:** midnight Maggi, proxy attendance, submission rush, jury and viva, antakshari on the roof, batch photo, Holi
- **Sit down with your plate:** order at a canteen, find a table and let a friend join you
- **Listen to Campus Radio** while you walk, with stations for chai, rain, night and riding, or play songs from your own computer
- **Talk to people**, change the time of day and weather, and take pictures in photo mode

## Controls

| Key | Does | Key | Does |
|---|---|---|---|
| W A S D | Move | B | Cycle, bike, car |
| Shift | Run | C | Book a cab |
| Space | Jump | M | Map |
| Drag | Look around | P | Photo mode |
| E | Use, sit, talk | Esc | Settings |
| R | Campus Radio | N | Next song |
| U | Phone | K | Postcard |

Best on a laptop with Chrome or Edge. The first opening loads up to about 30 MB. If it feels slow, lower the picture quality in Settings.

Two features are switched off in this public version: live answers to words you type yourself, and speaking into the microphone.

## How it's built

Plain JavaScript modules and [three.js](https://threejs.org), with no build step.

| Folder | What is in it |
|---|---|
| `js/buildings/` | Every building, drawn in code from its real footprint |
| `js/env/` | Ground, roads, trees, sky and weather |
| `js/life/` | People, vehicles, games, food and college activities |
| `js/ui/` | Map, menus, photo mode and sound |
| `js/core/` | The engine and the drawing tools behind the buildings |
| `data/`, `tex/`, `music/` | Campus plan, ground heights, people, surfaces, songs |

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
| Emblem on the buildings | Property of MANIT Bhopal, shown as it stands on campus; see [CREDITS.md](CREDITS.md) |
| Songs | Open Lo-Fi (CC0), the 0 A.D. soundtrack by Wildfire Games (CC BY-SA 3.0) and two pieces composed in code for this project, all listed in [CREDITS.md](CREDITS.md) |

Buildings were modelled by eye from reference photographs, none of which are included.

© 2026 Shubham Suryawanshi. All rights reserved, except the parts above that come under their own licences. This is an independent project, not an official MANIT website. All people in it are fictional.
