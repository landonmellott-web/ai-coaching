# Mellott Reels Pipeline

This pipeline turns any live 3D plan tour into a pack of about 10 finished Instagram Reels. The files are 1080×1920, silent and carry the **MELLOTT MARKETING** watermark. Each pack also gets a ready-to-paste caption file.

You don't need to film anything or edit by hand. The pipeline opens the tour in a headless browser and uses it the way a buyer would: it taps each room, drags to look around and scrolls to zoom. The page clock is frozen and moved forward one frame at a time, so every move is smooth. This works on every tour viewer, old and new. Then it cuts the footage into reels: a hook in the first 2.6s, quick cuts on a beat grid, room labels and a comment-to-DM call to action at the end.

## Run it

```bash
cd content-pipeline
./run.sh https://tours.mellottmarketing.com/parkview-unit-a/   # one tour -> ~10 reels
./run.sh tours.txt                                             # every tour in the list + showcase reels
FEATURE=parkview ./run.sh tours.txt                            # lead the showcase with Parkview
```

`tours.txt` holds the latest tours you want to feature, newest first. Put new demos at the top as they ship.

### Showcase reels (`output/_showcase/`)

When you run the whole list, the pipeline also cuts portfolio reels that mix the tours together:

| Reel | Hook |
|---|---|
| S01 latest-tours | OUR LATEST 3D TOURS: the best shot from each tour, labelled with the plan name |
| S02 not-photos-mix | THESE AREN'T PHOTOS → IT'S A 3D PLAN TOUR |
| S03 how-it-works | HOW BUYERS TOUR YOUR FLOOR PLAN: the real tour controls, tapping room to room |
| S04 a-vs-b | PARKVIEW CONDOS: UNIT A OR UNIT F? Matching rooms back to back, to bait comments |
| S05 featured-… | A full labelled walkthrough of the featured tour |

Each tour ends up in `output/<slug>/`:

| Path | What it is |
|---|---|
| `reels/*.mp4` | Post-ready reels, about 10 per tour |
| `captions.md` | A caption and hashtags for each reel |
| `qa/*.png` | Hook, middle and end frames from each reel, for a 10-second check before posting |
| `capture/` | Raw vertical footage: per room a pan, a push-in and a pan with the tour controls showing, plus the cover, the floor plan and the rotating 3D floor plan. Reuse it for new cuts without re-recording. |
| `edls/*.json` | The edit for each reel: which clips, in what order and with what text. Change one and render it again. |

Recording takes about 5 minutes per room, so a 6-room condo takes about 30 minutes. Run several tours at once on separate cores. Rendering takes about 30s per reel.
You need Node with Playwright, Python 3 and ffmpeg. All three are already in the Claude Code cloud container.

## The ten-pack

| # | Reel | Hook | Why it works |
|---|---|---|---|
| 01 | full-tour | WALK THROUGH THE CARSON | A tour teaser with the best rooms, ending on the 3D floor plan |
| 02 | not-photos | THESE AREN’T PHOTOS → *IT’S A 3D PLAN TOUR* | **The hook for builders.** The reveal is the pitch. |
| 03 | plan-to-walkthrough | YOUR FLOOR PLAN → A WALKTHROUGH | A product demo with the gold walk circles and room chips visible |
| 04 | kitchen | THIS KITCHEN THOUGH… | One room in depth, to bait comments |
| 05 | primary-suite | THE PRIMARY SUITE | One room in depth |
| 06 | dollhouse | THE WHOLE HOUSE. IN 3D. | Shows off the 3D floor plan |
| 07 | would-you-build | WOULD YOU BUILD THIS? | A question hook that drives comments |
| 08 | reverse-tour | THE BACKYARD SOLD ME | A variation that starts in the backyard and works back |
| 09 | room-by-room | EVERY ROOM | Labels every room (names and sizes come from the tour), made to be saved |
| 10 | by-the-numbers / pov | Sq ft and beds, **only if the tour's cover states them** | |

Reels end on **COMMENT "TOUR"**. Set up an auto-DM for that keyword (ManyChat or Instagram's built-in automation) that sends a tour link, and each reel works as a lead magnet aimed at builders.

## Rules built into the pipeline

- The word "AI" never appears. Captions say "3D plan tours" or "CAD visualization", in line with the tour language rule.
- No invented facts. Sq ft, bed and bath counts come only from the tour's own cover text. Room sizes come only from the tour's own room labels.
- The output has no audio. Add a trending sound in the Instagram app, which helps reach and avoids copyright trouble. Cuts are paced for roughly 90–110 BPM.
- Client tours show the builder's branding on the cover. Before you post a client's plan on your own account, make sure they're happy to be shown as portfolio work.

## Making changes

- **Change the watermark or handle:** pass `--watermark "..."` or `--handle @...` through `run.sh`, or edit `make_pack.py`.
- **Re-cut without re-recording:** edit `output/<slug>/edls/NN.json`, then run `python3 scripts/render_short.py edl.json out.mp4`.
- **Record fewer or more rooms:** set `MAX_ROOMS=6 ./run.sh ...`. The default is 8. Each room takes about 5 minutes to record.
- **New concept:** add an `add(...)` block in `scripts/make_pack.py`. It can use `seg(room, "push"|"pan"|"ui", seconds)`, `still("plan.png", s)` and `dollhouse(s)`.
- **Recorders:** `capture_any.js` is the default and works on any viewer that has a room thumbnail strip. `capture_tour.js` is the older, faster recorder for the Carson-style template (it uses the `S`, `NODES` and `setNode` globals) and also grabs the 2D plan overlay.
