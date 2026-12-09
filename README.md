# more-tracks-mod

4 new tracks for Moorhuhn Kart: Open Source Edition, raced together in the Grand Tour Cup. Open the project in Unity 6000.6.4f1, select `Packages/org.mhkose.mod.moretracks/MoreTracks.asset` and build it with MHK > Modding > Build Selected Packs as Mods. To try a build in the game project's play mode, add this project's `Builds/Mods` folder with MHK > Modding > Dev Mods Folders > Add Folder... in the game project. Leave play mode in the game project before you build, because a mod file replaced while play mode has it open can crash the editor.

The Grand Tour Cup (`Cups/moretracks_cup.asset`, id `moretracks.cup_grand_tour`) races Tulip Valley, Alpine Pass, Dusty Gulch and Coconut Cove in that order. Each track is 1.7 to 2.3 km a lap and runs 3 laps. A row of 4 item boxes stands about every 450 m (4 or 5 rows a lap), spread to the road's width, with a special box on each route and one on the main road about half a lap in. Every track has a night overlay. Alpine Pass runs forward only and has snow instead of rain. The other tracks can be driven in reverse and in the rain, and Dusty Gulch in a sandstorm too.

Each track is a string of different sections rather than one loop round the map, with a jump over a gap, a covered stretch and at least one route of its own beside the main road. The minimap shows the main road only. Barriers line most roads. Above them a reset curtain rises to 11 m and the ground beyond them resets a kart too, so a kart thrown over a barrier is put back on the track. Some stretches are open ground without barriers (a frozen lake, a beach, a village), where the ground resets a kart only beyond the open area or in water too deep to drive through. Where a jump crosses a gap, a fall zone under it catches karts that come up short.

The generator lays each track out at twice its size and the export halves it, while roads and props keep 0.8 of their modelled size, so the roads are about 12 m wide like those of Moorhuhn Kart 2. Dirt, sand, grass and snow throw up dust in their own colour, and wooden bridges and piers rumble under the wheels.

## Tulip Valley

A 2.27 km country circuit from the Dutch polder up into a green valley. The grid stands between grandstands on the start straight along the south of the polder. The road follows the canal past a row of windmills and canal houses, then jumps the canal where the drawbridge is raised. It runs north through the cobbled village past the church and turns west across the tulip fields. It climbs the pass into the valley and runs east along the valley floor on a dirt lane between pastures, farms, hedgerows and the river, with herds of cows and sheep. At the head of the valley it climbs to the balcony road along the northern slope, 17 m up, and runs back west above the valley. From there it winds down through the woods on the western hills, crosses the canal on a bridge and returns to the start.

The barn shortcut (`Route 1 (barn)`) is a dirt track of 86 m through a long barn at a farm, against 98 m of main road. The tulip fields are rows of upright cut-out cards in red, yellow, pink, orange and purple, with ditches and reeds between them. The windmill sails turn with the SDK's `Spinner`. A kart that misses the canal jump drops into the water and respawns.

## Alpine Pass

A 1.74 km mountain circuit that climbs from the lakeside village to 34 m and back. The grid stands in a village of chalets with a cobbled street. The road skirts the frozen lake and climbs the south-eastern face of the mountain in a ladder of hairpins with guard rails. It runs under an avalanche gallery to the glacier and goes into the mountain through an ice cave, about a ninth of the lap, that swells into chambers and narrows between them, with big ice spikes hanging from its vault and rising from its floor, icicles and glowing crystals. Out of the cave's western mouth it jumps onto a steep ski run with wooden rails, where single pines stand in the way, and jumps off the foot of the run onto the forest road, which winds down through the pine forest to the village.

The frozen lake (`Route 1 (frozen lake)`) is level open ice without barriers. Its straight line across is 169 m against 186 m of road round it, the lake's own ice without lines along it, and karts slide on `Ice` anywhere on the lake. 3 holes in the ice south of the line drop a kart that strays into them into dark water, which resets it. The packed snow of the summit, the cave and the ski run is `Snow`, the snow beyond the barriers is deep snow (offroad). The forest is single 3D pines near the road and single pine cards further off, each standing on the slope.

## Dusty Gulch

A 1.82 km Wild West circuit, about 40% of it on the railway's track. All of the railway is railroad the karts may drive on. The grid stands on the dirt main street of the town, with the rails down the middle of the street. The trail leaves town through a slot canyon under a natural rock arch, climbs a switchback onto the high mesa and jumps the crack in it. Down from the mesa it joins the railroad on the ledge under the northern rim, crosses the arroyo on the trestle and follows the line round the north-east corner and down the east side. It leaves the line for a loop through the middle of the valley past the ranch and over the creek twice, bores through the butte in the old mine and takes the railroad again west over the dunes back into town.

2 steam trains, each with a tender and 2 wagons, run round the valley the other way round from the karts, half a railway apart, so a train comes towards the karts on each railroad about once a minute. Each engine chuffs as it runs and whistles before it runs onto a railroad. On the railroad the karts drive on the sleepers between wide shoulders of loose sand that slow them down, and a kart touching a train is flattened. The computer drivers count the shoulders as road and swerve onto them when a train comes (`TrackHazard.aiAvoids`, an SDK change that came with this mod). Where the rails leave the main road, they run on railroads of their own. The west railroad (`Route 3 (west railroad)`, 619 m against 510 m) runs from the north end of the town up the west side of the valley and along under the northern rim to the ledge. Where the main road turns west for its loop through the valley, the railroad tunnel (`Route 4 (railroad tunnel)`, 479 m against 561 m) bends east in a wide U into the mountains, through a slot canyon, round the bend in a tunnel and back through another slot canyon. Beside each railroad a trail of its own winds through the scenery. The hoodoo trail (`Route 1 (hoodoo trail)`, 190 m against 209 m) runs between the rock towers on the east side, the dune trail (`Route 2 (dune trail)`, 302 m against 286 m) over the dunes in the south.

## Coconut Cove

A 1.89 km island circuit, almost half of it through rainforest. The grid stands on the packed sand road along the beach, open to the sand and the shallows on both sides, with umbrellas, tiki bars, huts and boats on the seaward side. The road jumps the river's mouth from one wooden pier to the next and climbs over the headland under a rock arch by the lighthouse. It then turns inland into the rainforest on a dirt track, where giant trees stand at the edge of the path and spread their thick roots across it, sunk into the path so they stand some 25 cm proud. It runs north along the east of the island and west along the foot of the cliffs past the waterfall. Back east down the jungle valley it runs through the village of huts round a campfire, open ground the karts may drive across, while the treetop route (`Route 2 (treetops)`, 233 m against 245 m) climbs onto plank walkways on stilts past the treehouses above it. It leaves the forest on an asphalt road through the palms and comes down past the lagoon to the beach.

The lagoon route (`Route 1 (lagoon ford)`) fords straight through the shallow lagoon: 140 m against 230 m round it, but the water slows karts like offroad ground. On the beach and in the village the ground resets a kart only beyond the open area or in water deeper than 0.8 m. The sea fills the horizon to the south.

## Water

Water surfaces have material names with the word Water or Sea (`TV_Water`, `CC_Sea`), so the game swaps in its HD water shader. Since the SDK change that came with this mod, it does so at every graphics preset, fades the water with its depth over the bed and draws foam where the bed comes close to the surface. On water narrower than about 70 m the foam keeps to about a tenth of its width (the game measures each water renderer's width from above as the track loads). The Low preset uses the shader's cheap branch. Each water surface reaches over its banks, so no strip of lower ground shows at its shore. Rivers can run downhill (`WaterSpec.sloped`), with their bed and surface following the heights of their centre line.

## How it is made

The Unity project has no C# scripts. Each track is a scene, FBX models, prefabs, MHK/Lit materials and textures in `Packages/org.mhkose.mod.moretracks/Tracks/moretracks_<track>/`. Textures used by several tracks are in `Tracks/Shared/Textures` (`mt_*`).

### Track geometry

`Source/blender/trackgen` generates the track geometry. The shared modules build the roads, kerbs, barriers, terrain, water, mountains, sky dome and foliage cards, and place the props. Each track is one module in `trackgen/tracks/` (with a second module for its props where the list is long) that sets the road centre lines as Catmull-Rom control points with their heights and widths, the zones and their surfaces, the terrain shape and the decorations. Build a track with:

```
blender -b --factory-startup -P Source/blender/trackgen/build.py -- <project folder> <track>
```

The script writes `Source/blender/<track>.blend`, the FBX files and `Source/blender/<track>_layout.json` with the props, racing line, routes, start gantry, jumps, trains, campfires and lighting values, all at the output scale (`Track.scale`). Each group is one FBX in the track's `Models` folder, named with the track's prefix (`tv`, `al`, `dg`, `cc`):

| FBX | Content |
| --- | --- |
| `<prefix>_ground` | Terrain in 96 m tiles and the roads in 160 m chunks, each with its own lightmap UVs |
| `<prefix>_details` | Start gantry, water, fade decals, covered stretches, the railway and the track's own procedural meshes (hoodoos, boulders, crossing signs, telegraph poles, slalom gates, waterfall, the ice cave, the holes in the ice, the railroad tunnel, giant tree roots, treehouses, the campfire) |
| `<prefix>_barriers` | Fences, hedges, walls, snow banks, guard rails, ropes, bridge decks and piers |
| `<prefix>_foliage` | Cut-out cards for tulip rows, tufts, reeds, scrub, beach grass and tree bands, in 96 m chunks |
| `<prefix>_mountains` | Ring of foothills and mountains around the track, smooth-shaded, with snow (or meadow) blended over the rock by vertex alpha, forest cards and houses on the foothills |
| `<prefix>_sky` | Sky dome | 1,152 | 1,152 | 1,152 | 1,152 |
| `<prefix>_collision`, `<prefix>_collision_terrain` | Collision meshes per driving surface, barrier walls, the fall zones under jumps and the reset curtains and ground beyond the barriers |
| `dg_train` | The trains' tenders and wagons |

A track module describes its features with small specs from `trackgen/track.py`:

| Spec | What it makes |
| --- | --- |
| `RoadSpec` | Main loop or shortcut, with its half width per control point. A shortcut takes the main road's height along each end while their barriers stay close. Where 2 roads meet, a shortcut's surface and side strips meet the main road's surface and run-off from just below, and the main road's side strips sink under the shortcut's surface, so the ground between them has no gap or lip. On the inside of a tight bend the road eases to one height for the whole bend, so the crowded inner edges of a hairpin lie level |
| `JumpSpec` | A gap in a road with a kicker on each side and a fall zone under it |
| `CoverSpec` | A roofed stretch (`barn`, `mine`, `gallery`, `arch`, or `icecave` and `tunnel` carved into a mountain built over them) |
| `WaterSpec` | Canal, river, lake or dry gully dug into the terrain, with bridges where roads cross it, fords where it is fordable (`ford`) and a surface that can run downhill (`sloped`) |
| `RailSpec` | A railway loop with its bed, rails set into the roads it runs along (a railroad where the road's surface is one of `Track.rail_surfaces`), trestles, and the number of trains and where they start |

A track also names its open zones (`open_zones`, no barriers and the reset ground that far from the road), the zones whose road lies flush in the ground, the ground being the road there (`flush_zones`), holes in the ground to fall through (`ground_holes`), the zones built as decks over the ground (`deck_zones`) or on stilts (`stilt_zones`), the physics of the bare ground per material (`ground_physics`) and of the run-off per zone (`runoff_zone_physics`), the width of the racing line where it differs from the road's (`line_widths`), the dust colour of its surfaces (`dust_colours`) and the ground materials whose texture is projected in world space with the SDK's `MHK/Lit` world projection, so cliffs and steep slopes keep its proportions (`ground_tiles`). `Track.size` scales the roads, props and foliage in the layout's units, `Track.scale` the whole track on export.

Where the road surface changes, for example from asphalt to cobbles, a strip of cut-out decals lays one surface over the other. The decal textures have per-stone or blob alpha, and the vertex alpha fades from 1 to 0.5 along the strip, so the patches thin out over 7 m. Ground materials listed in a track's `ground_fades` fade over their neighbours the same way, with blob-alpha copies of their textures on the terrain tiles where 2 materials meet.

### Unity assembly

`Source/unity` contains the editor snippets that turn the generated files into Unity assets. They are C# method bodies for the `execute_code` tool of MCP for Unity. `compose.sh <track> <prefix> <snippet>` prints a snippet with its track constants:

| Snippet | What it does |
| --- | --- |
| `assets` | Imports the textures, creates the materials named in the FBX files and the prop prefabs with their colliders |
| `scene` | Builds the track scene from the layout. It places the models and props, the collisions with each surface's dust and sound, the racing line, routes, checkpoints, grid and item boxes, the trains with their animation clip (a `PropAnimator` on the race clock), their running sound and whistles, the campfires, the sky and the lights |
| `shots` | Renders review shots of a lap and of the layout to `/tmp/tvshots/<track>` |
| `preview` | Renders the track preview and sets it as the track's preview and icon |
| `cup` | Creates the Grand Tour Cup and adds it to the pack |

After the scenes, `MHK.Editor.Tracks.CoreVariantSetup.Run` with `Source/variants.json` makes the variant overlay scenes listed there, and `MHK.Editor.Lighting.TrackLightBaker.BakeTrack` bakes each scene. The lighting profile is `Tracks/Shared/moretracks_lighting.asset`. Barriers, foliage, mountains and the sea stay out of the bake, and the colour lightmaps are capped at 512 pixels.

### Props

The props were generated with the Meshy CLI (`Source/meshy`). Each prop got a concept image (text-to-image) and then a low-poly textured model made from it (image-to-3d with smart topology). `Source/meshy/pipeline.py` keeps every task id in `state.json`, so a rerun downloads instead of generating again. `Source/blender/optimize_props.py` brings each GLB to its triangle budget in `Source/blender/props.json`. It decimates the model 4 ways (welded, as imported, remeshed first, inside faces removed first) and keeps the try closest to the original's surface, then lays out new UVs and copies the original's colours onto them. Props within budget keep their own UVs and texture. It scales each prop from the original model, puts its origin at the bottom centre and exports an FBX and a JPEG texture into the track that uses it (`optimize_props.py <project> <prop>...` redoes only those props). The steam locomotive is a Meshy model too. Its tender and wagons, the hoodoos, the boulders and the other track furniture are built by the generator.

### Textures

Most ground, road, rock, snow, sand and sky textures are Meshy concept images. The newer ones (canyon walls and tops, the dirt, snow, sand and jungle road surfaces without wheel ruts, ice, the cave's ice, bark, planks, the avalanche gallery, the barn, the railway bed and the waterfall) were made with an image model, and `Source/textures/generated` holds them with their prompts in `prompts.json`. `Source/textures/process_textures.py` makes them tile, draws the kerb, checker, wood, rail and rope textures, lays the railway bed into the trail for the railroad surface, cuts the alpha of the decal textures, makes the blob-alpha copies of the fading ground textures and derives from each day sky its night sky and a sky for each weather the track offers. A night sky is twice the size of its day sky, so each star is a single faint texel instead of a white dot, and a snow sky has no painted flakes because the snowfall draws them. The pine and jungle tree bands and the single pine card are rendered from the prop models by `Source/blender/render_bands.py`. A mod build ships each texture's pixels as a loose file. Opaque textures are therefore JPEG files and cut-outs are palette PNG files. Only the decal textures are RGBA PNG files.

### Music

The music is instrumental songs made with Suno (model v6): a Dutch street-organ polka for Tulip Valley, an Alpine Ländler for Alpine Pass, a Wild West train-beat shuffle for Dusty Gulch and a steel-pan calypso for Coconut Cove, each about 1 minute long. `Source/music/suno` holds each song's lossless source and `songs.json` its style tags and Suno clip id. `Source/music/songs.py` trims the silence at the ends, fades out the 2 takes that stop abruptly and writes them to `Music` as Ogg Vorbis at -16 LUFS like the music of the other mods. The game plays a track's song again from the start when it ends.

### Sounds

The scripts in `Source/audio` synthesise the track sounds with numpy and scipy and write them as Ogg Vorbis. They make the running loop and the whistle of the Dusty Gulch trains, the crackling campfire of Coconut Cove and the rumble of wheels on wooden planks (`Tracks/Shared/Audio/mt_wood_rumble.ogg`), which every plank surface plays.

### Triangles

| Part | Tulip Valley | Alpine Pass | Dusty Gulch | Coconut Cove |
| --- | --- | --- | --- | --- |
| Terrain and roads | 99,506 | 84,628 | 116,906 | 91,478 |
| Foliage cards | 135,738 | 22,400 | 26,628 | 59,038 |
| Barriers and bridge decks | 25,602 | 15,876 | 32,010 | 19,886 |
| Details | 13,780 | 51,172 | 85,232 | 16,826 |
| Mountains | 20,962 | 24,332 | 19,402 | 21,152 |
| Sky dome | 1,152 | 1,152 | 1,152 | 1,152 |
| Trains | | | 1,176 | |
| Props | 402,961 (1,096) | 295,882 (657) | 278,347 (607) | 435,617 (797) |

The StandaloneOSX build is 61.4 MB of asset bundles and 31.4 MB of loose texture and music files.

## License

MIT. Game assets belong to their respective owners. If there is a problem with any of them, message me and I will remove it.
