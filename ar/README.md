# Poster AR: BMAC traceability poster

The web AR experience for the A0 poster *A Constraint-Enforced Relational Data Model for Traceable,
ML-Ready Battery Electrode Manufacturing*. When someone scans the QR code in section 2, this page opens.
They tap **Start AR** and point their phone at section 2 (the route) or section 4 (the schema). The matching
animation then locks onto the poster. Nothing needs installing because it runs in the phone's browser
(MindAR + A-Frame).

Anyone who isn't standing at the poster can watch both animations on the same page.

## What's in this folder
| File | Purpose |
|---|---|
| `index.html` | Landing page, AR mode and the fallback video player |
| `targets.mind` | The compiled image targets (0 = section 2 route, 1 = section 4 schema) |
| `media/route.mp4` | Section 2: files snap into tables, stations light up, lines become foreign keys, then a cell is traced back to its powder (15 s loop) |
| `media/schema.mp4` | Section 4: table groups join the chain, the access rules switch on, then the same trace runs (15 s loop) |
| `media/*.jpg` | Still frames shown before each video loads |
| `source/` | Scripts and target images used to make the videos and targets |

## Publish
1. Copy this `ar/` folder into the root of the `HBAT` repo in VS Code, then commit and push.
2. On GitHub, open **Settings → Pages**. Set **Source: Deploy from a branch** and **Branch: main**, with the folder set to `/ (root)`.
   If your Pages site already publishes from `/docs`, put the folder at `docs/ar/` instead. The URL stays the same.
3. After a minute or so, the page is live at **https://hamzadu.github.io/HBAT/ar/**.
   The QR code on the poster (`poster_v2.pptx`) already points to that address.
4. In `index.html`, replace `LINKEDIN_URL` and `EMAIL_ADDRESS` with your own.
5. If you want a LinkedIn QR on the desktop contact card, add one as `media/linkedin_qr.png`.

The repo has to be public, or on a plan that allows Pages for private repos.
Keep the file names the same in future updates, so the QR code on the poster never needs to change.

## If the poster changes
The AR tracking matches the exact pixels of section 2 and section 4. If you edit either section, regenerate
the target images and videos with the scripts in `source/`, then recompile `targets.mind`. The compiler is
at https://hiukim.github.io/mind-ar-js-doc/tools/compile (upload `target_route.png` first, then
`target_schema.png`).

## Before you share it
Get your group's approval before publishing. The schema animation includes lab photos, an SEM image and
cycling plots.
