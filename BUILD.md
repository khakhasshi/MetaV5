# Rebuild and validate

The published files were opened and tested with Blender 5.2.1 on macOS, with script auto-execution disabled. Playback needs only Blender. Source regeneration uses Python 3, NumPy, Pillow, Playwright Chromium and FFmpeg with libx264. Use a separate working copy since generation replaces the outputs.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m playwright install chromium
python3 project.py rebuild
python3 project.py verify
python3 project.py reports
python3 project.py video
```

Set BLENDER and FFMPEG to executable paths if needed. The bike builder searches BIKE_FONT_DIR for Arial family TTF files and falls back to Blender's built-in font. For non-macOS video builds set BIKE_HUD_FONT to a local TrueType file with Chinese glyphs. The render pass uses Blender Workbench with a GPU context. Allow several GB of working space. No font files or reference photos are bundled.

## Geometry

One scene unit is one millimetre. X points forward, Z points up, negative Y is the drivetrain side. The bottom bracket is the origin. The drive-side view was scaled to roughly 0.90 pixels/mm with a 1271 mm wheelbase. The construction coordinates in frame.py use an offset of (791, 1156) and a downward image axis. Loft junctions connect the seat tube, head and down tube. A split yoke straddles the seat tube. Edit the station lists to change contours.

S (−17, 76) and K (28, 146) are the fixed pivots. L (36, 72), T (22, 252) and the rear axle A (−439, 28) form one rigid triangle. The upper rocker drives H (−12, 252.421). Its distance to the frame mount B (210, 389) includes a rigid 50.649 mm yoke and a [210 × 55 mm shock](https://blisterreview.com/gear-reviews/commencal-meta-v5). H is fitted for 55 mm stroke over 150 mm vertical travel. The solver intersects two circles and bisects the rear triangle angle. It omits spring and damping forces.

The tangency solution accounts for lateral offsets and pulley wrap. Cage rotation closes a 124-link loop in the standard model. The experimental guide is centred at (−64, 84) mm with an effective circumference of twelve pitches and a 124-link loop. Both configurations keep the brake attached to the same triangle. The test stand assumes rigid engagement and omits overrun unless explicitly requested. All models have a fixed 32T × 28T working ratio.

## Validation scope

- project.py verify opens all five files, checks both 240-frame rigs, the 390-frame edit, and 483 extra fork poses at three steering angles. The chain geometry approximates pitch with chord segments. Sampled deviations from 12.7 mm reached 0.040 mm for stock and 0.150 mm for the roller.
- project.py reports measures each millimetre of travel in Blender, compares the bench constraints against the tangent model and generates the plots and gallery. The angle convention is positive for reverse crank rotation.
- To check suspension surfaces every millimetre with sweep.py and review additional mesh pairs at six poses, run the commands below. Inspect lines containing ` vs `. These discrete samples do not establish continuous clearance.
- The web exporter is maintained in [MTB-Lab](https://github.com/khakhasshi/MTB-Lab). It consumes both rig files, including their separate chain paths.

```sh
blender -b --disable-autoexec MetaV5_Rig.blend -P sweep.py
blender -b --disable-autoexec MetaV5_Rig.blend -P clearance.py
blender -b --disable-autoexec MetaV5_Idler.blend -P clearance.py
python3 tools/manifest.py
python3 tools/check.py
```

The manifest covers distributed scenes, images, CSV and JSON data. Rebuilds can differ due to fonts, rendering, metadata and Blender versions. Refresh checksums only after reviewing the generated files.
