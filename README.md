# more-tracks-mod

8 new tracks for Moorhuhn Kart: Open Source Edition, raced in 2 cups. Open the project in Unity 6000.6.4f1, select `Packages/org.mhkose.mod.moretracks/MoreTracks.asset` and build it with MHK > Modding > Build Selected Packs as Mods. To try a build in the game project's play mode, add this project's `Builds/Mods` folder with MHK > Modding > Dev Mods Folders > Add Folder... in the game project. Leave play mode in the game project before you build, because a mod file replaced while play mode has it open can crash the editor.

The Grand Tour Cup (`Cups/moretracks_cup.asset`, id `moretracks.cup_grand_tour`) races Tulip Valley, Alpine Pass, Dusty Gulch and Coconut Cove in that order. The Special Cup (`Cups/moretracks_cup_special.asset`, id `moretracks.cup_special`) races Ancient Greece, Stadium, North Pole and To Moon and Back. Each track is 1.7 to 2.3 km a lap and runs 3 laps. A row of 4 item boxes stands about every 450 m (4 or 5 rows a lap), spread to the road's width, with a special box on each route and one on the main road about half a lap in. Every track has a night overlay. Alpine Pass and North Pole run forward only and have snow instead of rain. The other tracks can be driven in reverse and in the rain, and Dusty Gulch in a sandstorm too.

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

## Ancient Greece

A 2.19 km lap of Athens in its golden age, round the Acropolis and over its top. The grid stands on the flagstones of the Agora among market stalls and statues. The road runs under the double colonnade of the Stoa of Attalos, with its coffered ceiling and hanging lanterns, below the Temple of Hephaestus on its knoll. It turns into the Plaka, cobbled lanes between whitewashed houses with blue doors and tavernas, and drives in through the arched facade of the Odeon of Herodes Atticus, across its open orchestra and out through a passage under the seating. It climbs the west face of the Acropolis in 3 legs with 2 hairpins between limestone walls, passes under the Propylaea and crosses the summit between the Erechtheion with its caryatids and the Parthenon, with the statue of Athena Promachos between them. Down the north-east slope it jumps a trench in the broken city wall from one plank kicker to the next. It runs through the vineyards on a dirt road, once round inside the marble tiers of the Panathenaic Stadium and back between the columns of the Temple of Olympian Zeus and under Hadrian's Arch to the Agora.

The olive grove route (`Route 1 (olive grove)`) is a grassy lane of 221 m between old olive trees, against 269 m of vineyard road round it. The Agora and the Odeon are open ground, where the ground resets a kart only beyond the open area. The generator builds the temples, the Stoa, the Odeon, the stadium and the arch (`tracks/ancient_greece_buildings.py`) with columns of all 3 orders and painted friezes and pediments. Triremes row slow loops on the sea to the south, braziers burn at the start, the Odeon, the Propylaea, the stadium gate and Hadrian's Arch, and cicadas sing in the olive grove.

## Stadium

A 1.94 km city circuit round the cup final in a big football stadium. The grid stands on the fan mile, a plaza of red tiles with fan tents, food trucks, team buses, the cup trophy and the home club's lion mascot. The road climbs the ramp of the multi-storey car park and jumps from its top deck onto the stadium's concourse, a deck on stilts round the outside of the bowl, under the big STADIUM letters. It spirals down along the bowl and comes out of the players' tunnel onto the running track round the pitch while the match is on, under 12 rows of red and blue fans and the roof ring with its floodlights. A big screen at each end shows the score. The players and the referee run their loops on the pitch, and the goalkeepers shuffle in their goals. They are solid, so a kart bounces off them. Now and then the giant ball rolls across the pitch and flattens a kart it touches, and the computer drivers steer round it. A crowd loop of chants and air horns plays in the bowl.

Out through the west tunnel the road crosses the trophy plaza with a giant cup on a round island, runs on a green tartan path across the club's training ground past 3 training pitches, the clubhouse and the club museum, and follows the boulevard with the tram line in its tree-lined median. It runs along the river on a brick promenade, crosses the river under 2 red steel arches with the TV tower beyond, dives under the tram station and winds over cobbles through the old town. The last street before the fan mile belongs to the fans, its road painted in the teams' colours under bunting, with fans behind the fences. Each of these streets has its own surface and barriers.

The pitch route (`Route 1 (pitch)`) crosses the grass behind the west goal, 99 m against 115 m of running track, through the players' lanes and the ball's path. The pitch round it and the fan mile are open ground. The players' tunnels and the underpass under the tram station are the covered stretches.

## North Pole

A 1.94 km Christmas circuit from Santa's village through his toy factory and over the frozen sea, in snow all the way round. The grid stands on the cobbled main street between gingerbread houses and red log cottages, Santa's cottage and the big Christmas tree with presents round it. The road passes the reindeer stables and runs into the toy factory, a red-brick hall of 155 by 70 m with smoking chimneys, coloured lights along its eaves and a SANTA'S TOY FACTORY sign over its doors. Inside, the aisle winds over the wooden floor between candy-cane pillars, workbenches with elves and giant brass gears turning on the walls, while presents and toys ride a small conveyor along the wall. Out of the hall the road takes the sleigh runway past Santa's sleigh and its reindeer and jumps the ice crevasse at its end. It crosses the frozen sea for 340 m between icebergs and an igloo camp with polar bears, winds through the candy-cane forest under striped gates hung with lights and goes through an ice tunnel of 140 m back to the village.

The conveyor belt route (`Route 1 (conveyor belt)`) runs through the hall on a rubber belt that pushes the karts forward at 6 m/s, 321 m against 335 m of main road. The belt is a `Push` zone with its texture scrolling at the same speed. 4 gift-wrapping presses stamp down every 3.2 s, one after the other, each over 40% of the belt from alternate sides, and a press that lands on a kart flattens it. The frozen sea is open ice without barriers where karts slide anywhere, with 2 holes beside the road that drop a kart into the water. The factory hums with machines, the presses thump, and the hall's lamps light the bake.

## To Moon and Back

A 1.97 km circuit through a city of the future and, for a third of the lap, over the Moon. The Moon lies inside the Lunar Gateway, a closed dome 360 m across at the east end of the city. The grid stands on Skyline Boulevard, a dark road with cyan neon edges between glass towers, with hover cars flying loops overhead. The road climbs onto the skyway, a deck 15 m up that weaves between the towers and runs through a glass tube, and comes down into Portal Plaza in front of the dome's wall, where it drives through a glowing ring. Inside the dome the sky is space with the Earth over the horizon. A regolith road lined with moon rock runs round the rim of the big crater past rovers, astronauts, radar dishes and solar panels, jumps a small crater and crosses the moon base among habitat modules, landers and rockets on their pads. A second ring leads back into the city, where the road runs under the roof of the neon arcade with drones buzzing about, then through a park and along a canal back to the boulevard.

The whole dome is a low-gravity zone (`moretracks.moon_gravity`, 0.45 times the gravity with 1.5 times the grip), so the karts float over the crests and the crater jump is a long, slow flight over a 12 m gap. The crater route (`Route 1 (crater floor)`) drops into the big crater and crosses its floor, 220 m against 201 m of rim road. Portal Plaza and the moon base are open ground. The rings are openings in the dome's wall with a swirling film across them, and they hum. The dome's inner shell is a space panorama without fog.

## Water

Water surfaces have material names with the word Water or Sea (`TV_Water`, `CC_Sea`), so the game swaps in its HD water shader. Since the SDK change that came with this mod, it does so at every graphics preset, fades the water with its depth over the bed and draws foam where the bed comes close to the surface. On water narrower than about 70 m the foam keeps to about a tenth of its width (the game measures each water renderer's width from above as the track loads). The Low preset uses the shader's cheap branch. Each water surface reaches over its banks, so no strip of lower ground shows at its shore. Rivers can run downhill (`WaterSpec.sloped`), with their bed and surface following the heights of their centre line.

## How it is made

The Unity project has no C# scripts. Each track is a scene, FBX models, prefabs, MHK/Lit materials and textures in `Packages/org.mhkose.mod.moretracks/Tracks/moretracks_<track>/`. Textures used by several tracks are in `Tracks/Shared/Textures` (`mt_*`).

### Track geometry

`Source/blender/trackgen` generates the track geometry. The shared modules build the roads, kerbs, barriers, terrain, water, mountains, sky dome and foliage cards, and place the props. Each track is a module in `trackgen/tracks/` that sets the road centre lines as Catmull-Rom control points with their heights and widths, the zones and their surfaces, the terrain shape and the decorations. Modules of its own next to it (`<track>_*.py`) hold a long prop list or the track's buildings and machines, such as the temples of Ancient Greece, the stadium bowl, the toy factory or the Moon's dome. Build a track with:

```
blender -b --factory-startup -P Source/blender/trackgen/build.py -- <project folder> <track>
```

The script writes `Source/blender/<track>.blend`, the FBX files and `Source/blender/<track>_layout.json` with the props, racing line, routes, start gantry, jumps, trains, campfires, moving parts, zones and lighting values, all at the output scale (`Track.scale`). Each group is one FBX in the track's `Models` folder, named with the track's prefix (`tv`, `al`, `dg`, `cc`, `ag`, `sd`, `np`, `mb`):

| FBX | Content |
| --- | --- |
| `<prefix>_ground` | Terrain in 96 m tiles and the roads in 160 m chunks, each with its own lightmap UVs |
| `<prefix>_details` | Start gantry, water, fade decals, covered stretches, the railway and the track's own procedural meshes (hoodoos, boulders, crossing signs, telegraph poles, slalom gates, waterfall, the ice cave, the holes in the ice, the railroad tunnel, giant tree roots, treehouses, the campfire) |
| `<prefix>_barriers` | Fences, hedges, walls, snow banks, guard rails, ropes, bridge decks and piers |
| `<prefix>_foliage` | Cut-out cards for tulip rows, tufts, reeds, scrub, beach grass and tree bands, in 96 m chunks |
| `<prefix>_mountains` | Ring of foothills and mountains around the track, smooth-shaded, with snow (or meadow) blended over the rock by vertex alpha, forest cards and houses on the foothills |
| `<prefix>_sky` | Sky dome |
| `<prefix>_collision`, `<prefix>_collision_terrain` | Collision meshes per driving surface, barrier walls, the fall zones under jumps and the reset curtains and ground beyond the barriers |
| `<prefix>_movers` | Meshes of the track's own moving parts, such as the Stadium's ball and tram or the North Pole's presses and gears |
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
| `assets` | Imports the textures, creates the materials named in the FBX files and the prop prefabs with their colliders. Each material takes a built-in recipe or one from the track's `recipes/<track>.json` (texture, flags such as `tint`, `cutout`, `nofog`, `add`, `alpha0.4` or `scroll0,-1.25`), which also lists the track's collider shapes and texture import settings |
| `scene` | Builds the track scene from the layout. It places the models and props, the collisions with each surface's dust and sound, the racing line, routes, checkpoints, grid and item boxes, the trains with their animation clip (a `PropAnimator` on the race clock), their running sound and whistles, the campfires, the sky and the lights |
| `extras` | Adds the moving parts on the race clock (`PropAnimator`), as hazards that flatten a kart (`TrackHazard`), as moving walls or as decoration, the trigger zones (`TrackZone`, such as the conveyor belt and the Moon's low gravity) with the status effects they apply, sound spots, particle effects and the track's entry in the lighting profile |
| `shots` | Renders review shots of a lap and of the layout to `/tmp/tvshots/<track>` |
| `preview` | Renders the track preview and sets it as the track's preview and icon |
| `cup` | Creates the Grand Tour Cup and the Special Cup and adds them to the pack |

After the scenes, `MHK.Editor.Tracks.CoreVariantSetup.Run` with `Source/variants.json` makes the variant overlay scenes listed there, and `MHK.Editor.Lighting.TrackLightBaker.BakeTrack` bakes each scene. The lighting profile is `Tracks/Shared/moretracks_lighting.asset`. Barriers, foliage, mountains and the sea stay out of the bake, and the colour lightmaps are capped at 512 pixels. The bake moves the cut-out parts of a model, such as the fading decals on the terrain, into child renderers. The models are FBX files, which the bake leaves as they are, so it stores the split meshes in `<scene>/<scene>_CutoutSplits.asset` next to the lighting data.

### Props

The props were generated with the Meshy CLI (`Source/meshy`). Each prop got a concept image (text-to-image) and then a low-poly textured model made from it (image-to-3d with smart topology). `Source/meshy/pipeline.py` keeps every task id in `state.json`, so a rerun downloads instead of generating again. `Source/blender/optimize_props.py` brings each GLB to its triangle budget in `Source/blender/props.json`. It decimates the model 4 ways (welded, as imported, remeshed first, inside faces removed first) and keeps the try closest to the original's surface, then lays out new UVs and copies the original's colours onto them. Props within budget keep their own UVs and texture. It scales each prop from the original model, puts its origin at the bottom centre and exports an FBX and a JPEG texture into the track that uses it (`optimize_props.py <project> <prop>...` redoes only those props). The steam locomotive is a Meshy model too. Its tender and wagons, the hoodoos, the boulders and the other track furniture are built by the generator.

On the Special Cup's tracks Meshy made only the props, such as the footballers, the elves and reindeer or the Moon's rovers and landers. The generator builds their temples, stands, factory hall, towers and dome.

### Textures

Most ground, road, rock, snow, sand and sky textures are Meshy concept images. The newer ones (canyon walls and tops, the dirt, snow, sand and jungle road surfaces without wheel ruts, ice, the cave's ice, bark, planks, the avalanche gallery, the barn, the railway bed and the waterfall) were made with an image model, and `Source/textures/generated` holds them with their prompts in `prompts.json`. `Source/textures/process_textures.py` makes them tile, draws the kerb, checker, wood, rail and rope textures, lays the railway bed into the trail for the railroad surface, cuts the alpha of the decal textures, makes the blob-alpha copies of the fading ground textures and derives from each day sky its night sky and a sky for each weather the track offers. A night sky is twice the size of its day sky, so each star is a single faint texel instead of a white dot, and a snow sky has no painted flakes because the snowfall draws them. The pine and jungle tree bands and the single pine card are rendered from the prop models by `Source/blender/render_bands.py`. A mod build ships each texture's pixels as a loose file. Opaque textures are therefore JPEG files and cut-outs are palette PNG files. Only the decal textures are RGBA PNG files.

Each track of the Special Cup has a texture module of its own (`Source/textures/tracks/<track>.py`), which paints the textures that track needs, for example the friezes and pediments of the temples, the pitch with its mowing stripes and markings, the factory's sign and the space panorama inside the Moon's dome. `process_textures.py <project> shared` processes the shared textures and `process_textures.py <project> <track>...` the named tracks.

### Music

The music is instrumental songs made with Suno (model v6), each about 1 minute long. Tulip Valley has a Dutch street-organ polka, Alpine Pass an Alpine Ländler, Dusty Gulch a Wild West train-beat shuffle and Coconut Cove a steel-pan calypso. Ancient Greece has a Greek folk dance on bouzouki and lyre, Stadium a stadium-rock anthem with brass and handclaps, North Pole festive orchestral pop with sleigh bells and To Moon and Back a synthwave space disco. `Source/music/suno` holds each song's lossless source and `songs.json` its style tags and Suno clip id. `Source/music/songs.py` trims the silence at the ends, fades out the takes that stop abruptly and writes them to `Music` as Ogg Vorbis at -16 LUFS like the music of the other mods. The game plays a track's song again from the start when it ends.

### Sounds

The scripts in `Source/audio` synthesise the track sounds with numpy and scipy and write them as Ogg Vorbis. They make the running loop and the whistle of the Dusty Gulch trains, the crackling campfire of Coconut Cove and the rumble of wheels on wooden planks (`Tracks/Shared/Audio/mt_wood_rumble.ogg`), which every plank surface plays. The Special Cup adds the braziers and cicadas of Ancient Greece, the Stadium's crowd, the machines and presses of the toy factory and the hum of the Moon's portal rings.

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

| Part | Ancient Greece | Stadium | North Pole | To Moon and Back |
| --- | --- | --- | --- | --- |
| Terrain and roads | 103,224 | 95,216 | 81,744 | 108,524 |
| Foliage cards | 9,746 | 4,604 | 17,902 | 128 |
| Barriers and bridge decks | 14,064 | 12,562 | 19,284 | 14,618 |
| Details | 38,864 | 66,990 | 80,840 | 65,074 |
| Mountains | 20,512 | 20,890 | 24,438 | 21,950 |
| Sky dome | 1,152 | 1,152 | 1,152 | 1,152 |
| Moving parts | | 364 | 2,952 | |
| Props | 300,495 (616) | 187,635 (321) | 418,123 (621) | 197,546 (337) |

On the Low preset the Special Cup's tracks stay within the budget of an entry-level device (`DeviceProfile.LowEndPc` in the game project) in their heaviest variants, with at most 73 SetPass calls, 395,000 triangles and 374 particles a frame. Smoke counts most towards the particles, so each track has 2 smokes at most and the braziers of Ancient Greece burn without smoke.

The StandaloneOSX build is 106.1 MB of asset bundles and 64.7 MB of loose texture and music files.

## License

MIT. Game assets belong to their respective owners. If there is a problem with any of them, message me and I will remove it.
