# more-tracks-mod

16 tracks for Moorhuhn Kart: Open Source Edition, raced in 4 cups. Open the project in Unity 6000.6.4f1, select `Packages/org.mhkose.mod.moretracks/MoreTracks.asset` and build it with MHK > Modding > Build Selected Packs as Mods. To try a build in the game project's play mode, add this project's `Builds/Mods` folder with MHK > Modding > Dev Mods Folders > Add Folder... in the game project. Leave play mode in the game project before you build, because a mod file replaced while play mode has it open can crash the editor.

| Cup | Races | Asset in `Cups` | ID |
| --- | --- | --- | --- |
| Four Seasons | Tulip Valley, Coconut Cove, Firefly Fen, Alpine Pass | `moretracks_cup.asset` | `moretracks.cup_grand_tour` |
| Festive Cup | Stadium, Pinball Palace, Cakelandia, North Pole | `moretracks_cup_festive.asset` | `moretracks.cup_festive` |
| Timeless Cup | Ancient Greece, Scorpion Dungeon, Dusty Gulch, To Moon and Back | `moretracks_cup_timeless.asset` | `moretracks.cup_timeless` |
| Special Cup | Forest, Sketchbook Sprint, Thunderhead, The Junction | `moretracks_cup_special.asset` | `moretracks.cup_special` |

Four Seasons keeps the ID of the Grand Tour Cup it replaces, because saves store the IDs of the cups a player has won.

To Moon and Back and The Junction each run for 2 laps. The other courses run for 3. Look for rows of 4 item boxes about 450 m apart. Each side route has a special box. The main road has one near the middle of the lap. Every course has a night race. Snow replaces rain at North Pole and Alpine Pass. At Dusty Gulch you can choose clear weather or a sandstorm instead of rain. You can also drive Tulip Valley, Coconut Cove, Dusty Gulch, Ancient Greece, Stadium and To Moon and Back in reverse.

Look for a way off the road. You can steer through an orchard or take the dry ground around a bend. Banks and buildings hide the quicker lines from the road. The minimap shows only the main route. Where a barrier protects a drop, an 11 m reset curtain above it catches karts that fly over. In open country the reset starts beyond the playable ground or in deep water. Each jump has a reset floor under the gap.

The generator lays each track out at twice its size and the export halves it, while roads and props keep 0.8 of their modelled size, so the roads are about 12 m wide like those of Moorhuhn Kart 2. Dirt, sand, grass and snow throw up dust in their own colour, and wooden bridges and piers rumble under the wheels.

## Tulip Valley

The 2.31 km lap starts on the canal. Race past the turning sails, climb onto a 200 m mill run beside 3 paddle wheels and jump the raised drawbridge. From the cobbled village and flower market the road crosses the tulip fields, climbs into the pastures and follows the river. Watch the tractors at the cheese market. Each serves a row of stalls and turns out across one side of the road. You can squeeze between them. The balcony road looks down on the valley from 17 m before the descent through the woods.

Choose a line through the orchard and look for the churns behind the windbreak. The barn lane (`Route 1 (barn)`) takes 88 m against 98 m on the road. The dairy lane (`Route 2 (dairy lane)`) takes 222 m against 216 m through the market. Lamps mark the lock and barn doors. The windmill sails turn about the outer axle cap. The tulips grow in rows of upright cards between the ditches.

## Alpine Pass

The 2.11 km lap climbs 34 m from the lakeside village. After the first hairpins, swing out onto the snow under 6 moving gondolas. An avalanche gallery leads into the glacier. Follow the packed snow under the ice ribs and jump twice on the way down to the ski slope. The last 203 m run straight downhill. The slope opens to 60 m across, so pick your own line between 48 pines in staggered rows.

A road crosses the foot of the slope at right angles. The striped barricades on the right block another 81 m of road into the snowy forest. Turn left for the sawmill. Listen for the winch as the centre crane lowers a sling of logs into the right lane. The other 2 trolleys swing logs across the road. Pines and boulders near the village hide the entrance to the frozen lake (`Route 1 (frozen lake)`, 172 m against 186 m on the road). Keep clear of the 3 holes to the south.

## Dusty Gulch

About 40% of this 1.82 km lap runs on the railway. Start between the clock depot and the bank, take the slot canyon up to the mesa and jump the crack. Rejoin the line on the northern ledge and cross the arroyo on a timber trestle. On the way back through the ranch, pass between the cattle pens and time the crossing of the mine siding. An ore skip crosses every 6 s. Wait for it to unload at the bin before following it across the rails. The old mine leads back to the rails across the dunes. Watch the 4 semaphores for the trains.

The shoulders widen on the west railroad and in the tunnel. 2 steam trains, each with a tender and 2 wagons, run round the valley the other way round from the karts, half a railway apart, so a train comes towards the karts on each railroad about once a minute. Each engine chuffs as it runs and whistles before it runs onto a railroad. On the railroad the karts drive on the sleepers between wide shoulders of loose sand that slow them down, and a kart touching a train is flattened. The computer drivers count the shoulders as road and swerve onto them when a train comes (`TrackHazard.aiAvoids`, an SDK change that came with this mod). Where the rails leave the main road, they run on railroads of their own. The west railroad (`Route 3 (west railroad)`, 619 m against 510 m) runs from the north end of the town up the west side of the valley and along under the northern rim to the ledge. Where the main road turns west for its loop through the valley, the railroad tunnel (`Route 4 (railroad tunnel)`, 479 m against 561 m) bends east in a wide U into the mountains, through a slot canyon, round the bend in a tunnel and back through another slot canyon. Beside each railroad a trail of its own winds through the scenery. The hoodoo trail (`Route 1 (hoodoo trail)`, 186 m against 200 m) runs between the rock towers on the east side, the dune trail (`Route 2 (dune trail)`, 305 m against 286 m) over the dunes in the south. The rails run flush with the sand near the dunes. Look behind the outcrops for the trail. Lamps pick out the mine entrance and the end of the trestle.

## Coconut Cove

The 2.33 km island lap starts between fishing boats and drying nets. Pick a line past the boats and jump between the piers. The lighthouse marks the turn under the headland arch. In the rainforest, ride over the low bumps of the tree roots and climb onto the ledge behind the waterfall. Lanterns mark the way into a 519 m stretch of village under kapoks up to 54 m tall. Take the road by the campfire or climb to the 7 treehouses. The canopy route (`Route 2 (treetops)`, 383 m against 467 m) cuts across the bends on a 280 m wooden bridge. Both ways lead through the fallen trunk. The trees get shorter as the river opens into the lagoon.

Behind the net sheds, turn into the shallow lagoon (`Route 1 (lagoon ford)`). The ford takes 145 m against 230 m round the shore, but the water slows the kart. You can pass between the stilt landings. Water deeper than 0.8 m resets you. Look for cool light behind the waterfall and the warm lanterns inside the trunk.

## Ancient Greece

The 2.18 km lap starts among the market stalls of the Agora. Pass under the Stoa and time the run through the potters' yard in Plaka, where 3 carts of pottery cross the cobbles. Each cart travels the full width of the street. Cross behind it or it will flatten you. The paved squares and shoulders have the same grip as the road. Drive through the Odeon and climb the Acropolis past the Propylaea. Turn between the Erechtheion and the Parthenon and jump the trench in the broken wall. Beyond the vineyards, aim for the gold diamonds over the 4 alternating boost lanes of the Panathenaic Stadium. Hadrian's Arch leads back to the Agora.

Weave around the ruined press in the vineyard or drive under its lintel. Behind the vines a limestone path leads through the olive grove (`Route 1 (olive grove)`, 153 m against 293 m on the main road). Lanterns light the Stoa. Look out to sea from the hilltop to see the triremes rowing below.

## Stadium

The 1.94 km city circuit starts on the fan mile. Pass the food trucks and team buses, climb the car park and jump from the top deck onto the stadium concourse. Follow the spiral down into the players' tunnel. When you emerge onto the running track, look for the MHK 2 drivers in red and blue dresses. Watch their feet for the next kick. The keepers shuffle across the goalmouths and reach for the ball. Both the players on the pitch and the 2 giants on the training ground can flatten you. Drive under the long pass. The giant ball can flatten you when it lands.

Beyond the trophy plaza, a pair of goalkeepers guard the wings, 16 m from the boost pads. Time your run or take the open lane on the other side. Share the boulevard with the tram before turning onto the riverside promenade. Cross under the red steel arches and dive beneath the tram station. In the old town, drive under a ball lobbed across the cobbles or dodge it as it lands. Chase the alternating fan gates on the way home. There are 5 boost pads on the lap.

Behind the camera platforms, the pitch route (`Route 1 (pitch)`) cuts across the grass by the west goal. It takes 100 m against 115 m on the running track. Watch the ball under the floodlights. You can take either side of the trophy or leave the promenade by the kiosks. The players' tunnels and the tram underpass take you under cover.

## North Pole

This 1.94 km snow circuit starts at the village Christmas tree. The stables lead into the toy factory, a 155 by 70 m hall with elves at their benches and moving brass gears. Jump the crevasse at the end of the runway. At the striped lighthouse, follow the amber lanterns on the main line or the blue ones through the ice arch by the igloos (`Route 2 (lantern channel)`, 261 m against 254 m). The 209 m postal run through the candy woods has 4 loading bays. Listen for 2 sleighs coming the other way. On the way back to the village, drive through a 138 m ice tunnel. Look for snowflakes under the wheels and bands of coloured ice along the walls.

The conveyor belt route (`Route 1 (conveyor belt)`) runs through the hall on a rubber belt that pushes the karts forward at 6 m/s, 321 m against 335 m of main road. The belt is a `Push` zone with its texture scrolling at the same speed. 4 gift-wrapping presses stamp down every 3.2 s, one after the other, each over 40% of the belt from alternate sides, and a press that lands on a kart flattens it. Look behind the parcel racks for the belt. The lamps in the village and the loading bays light up the open snow. The whole lake stays open to the trees on the shore. Red and white rims mark 12 holes in the ice. Follow the lamps if you lose the channel.

## To Moon and Back

The 5.72 km lap takes you through 3.99 km of city streets and 1.73 km of lunar terrain. Race under the interchange, then come back over it on a glass deck. Watch the jets under the flying taxis and shuttles. They dip into the racing line in 6 places. The roads cross at different heights 6 times. Take the terminal cut (`Route 2`, 161 m against 239 m) or stay on the main road. Jump onto the spiral above the terminal. The glass tube leads to the blue gate and the Moon.

Wheel marks behind the ridge lead to the crater floor (`Route 1`, 179 m against 225 m on the rim). Pick a line past the rover beacons. Jump the impact pit and pass under the solar collectors. The amber gate brings you back above Skyline Boulevard. After the rooftop jump, take the canal express (`Route 3`, 198 m against 193 m) or stay high over the grid. The arcade leads down to the park. There are 17 boost pads on the lap.

The full racing line measures 5,893 m. Each crossing skips 88 m. The minimap follows the kart to the next stretch and shows only racers and items on that side. On the Moon, `moretracks.moon_gravity` sets gravity to 45% and grip to 150%. The pit jump spans 12 m with 104 m of straight road to land on in either direction. Rain stays in the city.

## Cakelandia

The 1.93 km lap starts on a birthday cake. After the slick icing, drop down the sponge steps and slip behind the rolling pin. Behind the layer cakes, cut through the gingerbread house on floury boards (`Route 1 (gingerbread house)`, 143 m against 179 m), or take the mint boost in the candy lane.

Drive between the stalls in the jelly bean market or turn onto the cream to pass through the arch. Follow the glow of the grates into the bakery. In the 159 m oven, 3 star cutters come down on alternate sides. Line up on the wafer ramp and jump 7.5 m over the sauce. The candy canes lead back to the icing tiers around Strawberry Stack.

## Scorpion Dungeon

Race through the mountain plaza and jump 7.5 m across the waterfall between the stone claws. The roof starts 330 m into the lap and ends at 1,920 m. That leaves 1,590 m of the 2.12 km lap inside the dungeon.

In the dark hall, 107 baked lights pick out the stairs, the 21 waterfalls and the floor under 4 descending pincers. Follow the falling water into the blue light of the cistern and look behind the spillway for the dry sluice (`Route 1`, 173 m against 211 m). A swinging sun guards the sluice. Another 3 pendulums cross the red mural maze. They sweep from wall to wall every 2 seconds. Wait for a blade to pass and drive behind it while it hangs by the wall. Round either pier of the open cloister, climb around the golden scorpion and follow the daylight through the broken sun gate.

## Forest

The sawmill feeds logs across the road at the start of the 2.06 km lap. Drive between 5 giant roots and through 2 hollow redwoods. In the meadow, swing wide around the redwood and look for the gap behind the mossy rocks. The stream bed (`Route 1 (stream bed)`) takes 174 m against 212 m on the dry ridge. Watch the swinging acorn by the cabin lanterns if you stay on the ridge.

The climb takes you 36.5 m above the mill. Keep to the centre as the logs roll in from either side. Jump the 7.5 m break in the trestle, then ride 4 alternating currents down the log flume.

## The Junction

An eclipse hangs over a broken station in the void. Drive across the ragged edges of the islands or slip down the clinker chute (`Route 3`, 270 m against 384 m). Jump the 7.5 m break in the stone. The first gate takes you to the Sun Court. Drive 1.89 km through the ruins. Dodge the beetles on the aqueduct or find the eclipse path (`Route 4`, 188 m against 363 m).

Each world leads back to the void. Across the next causeway lies Vitriol, a 1.65 km refinery under a sky of smog. Cut through the ribs of the sky serpent (`Route 1`, 175 m against 229 m) or climb the steps. At Tide Reef, follow the rays through 2.02 km of seabed and look for the salt mirror (`Route 5`, 204 m against 343 m). No rain reaches the reef. The last world winds 2.36 km through the clockworks. Take the high gear route (`Route 2`, 212 m against 185 m) to avoid the hammers. The last gate brings you to the broken spiral above the station.

The full line measures 12,812 m. The 8 portals skip 160 m apiece, so you drive 11,532 m per lap. Each crossing switches the minimap to the next stretch. There are 26 rows of item boxes. On tight bends the reset follows the inside bank. Cutting across the hollow drops you back on the road.

When half the field starts lap 2, listen for a crack above the grid. Rifts open in the void and 40 pieces of the road fall away. The 4 worlds beyond the portals stay intact. Glowing chevron boards hang over the outside of each bend on these roads and show over the crests. Watch the sky too. Meteors come in at an angle and land in a different place each time. The fire spreads up to 6.4 m from the impact. A kart caught in it blows up and respawns.

## Sketchbook Sprint

The 1,968 m lap starts between the pencils. Cut across the notebook behind the crayons, climb the coloured pencils and jump the tear in the ruler. The graph paper on the far side gives you 81 m to land before the descent to the paint tin.

Wet paint costs you about half your grip. Pick a dry line between the paint wells. The 3 erasers roll all the way across the pencil case. Slip behind them as they pass. On the chalkboard, look behind the books for the red bookmark. It takes 156 m to get round the stack instead of 202 m.

## Firefly Fen

Follow the fireflies from the wharf across the cattail flats. The current pulls you sideways in the shallows. Even brushing the side of a bullfrog flattens your kart. Jump the gap in the pier, then duck under the fishing lamps on the way down.

The woven willow roof keeps 258 m of the 2,024 m lap dry. Beyond it, a speed pad sits between the glowing mushrooms on the outside of the bend. The plank run under the roots cuts the 231 m turn round the peat beds to 153 m.

## Pinball Palace

A spring lane launches you onto a table with 2,027 m of track. The bumpers bounce you away without spinning you. Wait for the silver balls to roll past. They sweep the full width of the table. Climb under the score reels and through the striped return to jump the broken rail.

A hit from any of the 4 flippers knocks you back and spins you for 0.2 s. There is room between the tips even when the last pair swings in. Behind the drop targets, Rollover Alley takes 163 m to bypass the 225 m bonus loop.

## Thunderhead

Ride the tailwinds up a 70 m climb. Watch the windsocks for crosswinds on the approach to the first jump. Inside the hangar, cargo swings down into alternate lanes. Dive between the balloon baskets and line up for 2 more jumps on the wings.

The red biplane touches down on the right and the blue one on the left. A wingtip can flatten you. The air mail route takes a wider turn round the weather tower, with tailwinds of up to 8 m/s. Cut across the beacon apron to finish the 2,355 m lap.

## Water

Water surfaces have material names with the word Water or Sea (`TV_Water`, `CC_Sea`), so the game swaps in its HD water shader. Since the SDK change that came with this mod, it does so at every graphics preset, fades the water with its depth over the bed and draws foam where the bed comes close to the surface. On water narrower than about 70 m the foam keeps to about a tenth of its width (the game measures each water renderer's width from above as the track loads). The Low preset uses the shader's cheap branch. Each water surface reaches over its banks, so no strip of lower ground shows at its shore. Rivers can run downhill (`WaterSpec.sloped`), with their bed and surface following the heights of their centre line.

## How it is made

The Unity project has no C# scripts. Each track is a scene, FBX models, prefabs, MHK/Lit materials and textures in `Packages/org.mhkose.mod.moretracks/Tracks/moretracks_<track>/`. Textures used by several tracks are in `Tracks/Shared/Textures` (`mt_*`).

### Track geometry

`Source/blender/trackgen` generates the track geometry. The shared modules build the roads, kerbs, barriers, terrain, water, mountains, sky dome and foliage cards, and place the props. Each track is a module in `trackgen/tracks/` that sets the road centre lines as Catmull-Rom control points with their heights and widths, the zones and their surfaces, the terrain shape and the decorations. Modules of its own next to it (`<track>_*.py`) hold a long prop list or the track's buildings and machines, such as the temples of Ancient Greece, the stadium bowl, the toy factory or the Moon's solar farm. Build a track with:

```
blender -b --factory-startup -P Source/blender/trackgen/build.py -- <project folder> <track>
```

The script writes `Source/blender/<track>.blend`, the FBX files and `Source/blender/<track>_layout.json` with the props, racing line, routes, start gantry, jumps, trains, campfires, moving parts, zones and lighting values, all at the output scale (`Track.scale`). Each group is one FBX in the track's `Models` folder, named with the track's prefix (`tv`, `al`, `dg`, `cc`, `ag`, `sd`, `np`, `mb`):

| FBX | Content |
| --- | --- |
| `<prefix>_ground` | Terrain in 96 m tiles and the roads in 160 m chunks, each with its own lightmap UVs |
| `<prefix>_details` | Start gantry, water, fade decals, covered stretches, the railway and the track's own procedural meshes (hoodoos, boulders, crossing signs, telegraph poles, slalom gates, waterfall, the ice cave, the holes in the ice, the railroad tunnel, giant tree roots, treehouses, the campfire) |
| `<prefix>_barriers` | Fences, hedges, walls, snow banks, guard rails, ropes, bridge decks and piers. The walls meet at mitered corners and have textured ends at openings |
| `<prefix>_foliage` | Cut-out cards for tulip rows, tufts, reeds, scrub, beach grass and tree bands, in 96 m chunks |
| `<prefix>_mountains` | Ring of foothills and mountains around the track, smooth-shaded, with snow (or meadow) blended over the rock by vertex alpha, forest cards and houses on the foothills |
| `<prefix>_sky` | Sky dome |
| `<prefix>_collision`, `<prefix>_collision_terrain` | Collision meshes by surface and reset floors under jumps. The separate terrain file holds leftover ground only where the track needs it |
| `<prefix>_movers` | Meshes of the track's own moving parts, such as the Stadium's ball and tram or the North Pole's presses and gears |
| `al_lift`, `al_logs` | Cable cars and the working hoists with their slings of logs |
| `mb_orbit` | Lunar sky panorama |
| `dg_train` | The trains' tenders and wagons |

A track module describes its features with small specs from `trackgen/track.py`:

| Spec | What it makes |
| --- | --- |
| `RoadSpec` | Main loop or shortcut, with its half width per control point. A shortcut takes the main road's height along each end while their barriers stay close. Where 2 roads meet, a shortcut's surface and side strips meet the main road's surface and run-off from just below, and the main road's side strips sink under the shortcut's surface, so the ground between them has no gap or lip. On the inside of a tight bend the road eases to one height for the whole bend, so the crowded inner edges of a hairpin lie level |
| `JumpSpec` | A gap with a kicker on each side and a reset floor underneath. `ramp_zone` selects the surface of the kickers |
| `CoverSpec` | A roofed stretch (`barn`, `mine`, `gallery`, `arch`, or `icecave` and `tunnel` carved into a mountain built over them) |
| `WaterSpec` | Canal, river, lake or dry gully dug into the terrain, with bridges where roads cross it, fords where it is fordable (`ford`) and a surface that can run downhill (`sloped`) |
| `RailSpec` | A railway loop with its bed, rails set into the roads it runs along (a railroad where the road's surface is one of `Track.rail_surfaces`), trestles, and the number of trains and where they start |

A track also names its open zones (`open_zones`, no barriers and the reset ground that far from the road), the zones whose road lies flush in the ground, the ground being the road there (`flush_zones`), holes in the ground to fall through (`ground_holes`), the zones built as decks over the ground (`deck_zones`) or on stilts (`stilt_zones`), the physics of the bare ground per material (`ground_physics`) and of the run-off per zone (`runoff_zone_physics`), the width of the racing line where it differs from the road's (`line_widths`), the dust colour of its surfaces (`dust_colours`) and the ground materials whose texture is projected in world space by `MHK/Lit` to prevent stretching on cliffs (`ground_tiles`). `Track.size` scales the road and the scenery in the layout's units, `Track.scale` the whole track on export.

Where the road changes from asphalt to cobbles, a strip of cut-out decals lays one surface over the other. The patches thin out across the strip. Each fade stops at the midpoint of a short crossing so opposing decals never overlap. The `ground_fades` list gives the order for blending terrain textures. `open_ground` returns a negative distance inside playable areas such as the frozen lake. List glass spans in `open_deck_zones` to omit the opaque underside.

### Unity assembly

`Source/unity` contains the editor snippets that turn the generated files into Unity assets. They are C# method bodies for the `execute_code` tool of MCP for Unity. `compose.sh <track> <prefix> <snippet>` prints a snippet with its track constants:

| Snippet | What it does |
| --- | --- |
| `assets` | Imports the textures, creates the materials named in the FBX files and the prop prefabs with their colliders. Each material takes a built-in recipe or one from the track's `recipes/<track>.json` (texture, flags such as `tint`, `cutout`, `nofog`, `add`, `alpha0.4` or `scroll0,-1.25`), which also lists the track's collider shapes and texture import settings |
| `flipbooks` | Imports the animation sheets as texture arrays and assigns them to the matching MHK/Lit materials |
| `scene` | Builds the track scene from the layout. It places the models and props, the collisions with each surface's dust and sound, the racing line, routes, checkpoints, grid and item boxes, the trains with their animation clip (a `PropAnimator` on the race clock), their running sound and whistles, the campfires, the sky and the lights |
| `extras` | Sets up moving objects and hazards on the race clock. Adds triggers, linked portals, regional skies, sound loops, particles and the lighting profile entry |
| `shots` | Renders review shots of a lap and of the layout to `/tmp/tvshots/<track>` |
| `preview` | Renders the track preview and icon. A recipe's optional `preview` gives path distances `from` and `aim`, camera `height` and lateral `offset`, target `lift` (all in game metres) and vertical `fov` in degrees |
| `cup` | Creates the 4 cup assets and adds them to the pack |

The `extras` step groups moving parts by period and whether they move a collider. A group normally loops from GO. Add a uniform scale after the quaternion in every animation key to grow a fire ring or shrink flying debris. For a global change, add an entry to `layout["events"]` with a name, lap and fraction of the field. Set a mover's `event` to that name. Its animation and impact sounds start on the event clock. Use `once` to hold the last pose. `platformUntil` gives a piece of ground a solid collider until its release time in seconds. See `the_junction_collapse.py` for an example. In an older game the solid pieces stay in place.

Use `layout["impacts"]` to select stretches of the racing line for falling hazards. `TrackImpact` picks new landing positions each cycle. Online drivers share a seed from the race ID. Time trials repeat the same sequence so ghosts see the same hazards. The expanding ring and its trigger share a radius and use `core.reaction.blast`.

Set `layout["laps"]` for a race shorter or longer than 3 laps. The cups leave `lapsOverride` at 0 so each track sets its own distance.

Stadium uses the MHK 2 driver mesh. `Source/blender/stadium_player.npz` holds the pose and mesh parts. Both teams share `Textures/sd_player.jpg`. To extract them again, run `python3 Source/blender/stadium_player.py ../mhk-os-mhk2-mod` from this project. The script needs Pillow plus the NumPy and SciPy libraries. A normal track build needs neither MHK 2 nor those Python packages.

A `Boost` zone without its own effect uses `moretracks.buff.speed_pad`. This uses the MHK3 and TINcan sound and raises both top speed and acceleration by 25% for 3 seconds. Set `effect` on a zone to tune a pad independently of its painted surface.

For a route with long portal crossings, set `ctx.layout["itemRows"]` to the row positions along the full main line. Use design metres from the finish, including the distance inside each gate. The exporter applies the track scale. `scene` moves boxes past transfers and jump landings.

The Junction uses `skyRegions` to select a panorama for each world. Each entry gives the bounds, material and whether the region shelters drivers from the weather. The 4 views share the station sky mesh. Set `width` and `yaw` on a sparkle emitter to cover the opening of a gate.

After the scenes, `MHK.Editor.Tracks.CoreVariantSetup.Run` with `Source/variants.json` makes the variant overlay scenes listed there, and `MHK.Editor.Lighting.TrackLightBaker.BakeTrack` bakes each scene. The lighting profile is `Tracks/Shared/moretracks_lighting.asset`. Barriers, foliage, mountains and the sea stay out of the bake, and the colour lightmaps are capped at 512 pixels. The bake moves the cut-out parts of a model, such as the fading decals on the terrain, into child renderers. The models are FBX files, which the bake leaves as they are, so it stores the split meshes in `<scene>/<scene>_CutoutSplits.asset` next to the lighting data. Use `bakedLights` to put a point light under a fixture on a larger mesh. Set `pos` in design metres and `range` in game metres. The baker uses its `color` and `intensity` for the light on the ground.

### Props

The imported props come from the Meshy CLI (`Source/meshy`). Each got a concept image (text-to-image) and then a low-poly textured model made from it (image-to-3d with smart topology). `Source/meshy/pipeline.py` keeps every task id in `state.json`, so a rerun downloads instead of generating again. `Source/blender/optimize_props.py` brings each GLB to its triangle budget in `Source/blender/props.json`. It decimates the model 4 ways (welded, as imported, remeshed first, inside faces removed first) and keeps the try closest to the original's surface, then lays out new UVs and copies the original's colours onto them. Props within budget keep their own UVs and texture. It scales each prop from the original model, puts its origin at the bottom centre and exports an FBX and a JPEG texture into the track that uses it (`optimize_props.py <project> <prop>...` redoes only those props). The steam locomotive is a Meshy model too. Its tender and wagons, the hoodoos, the boulders and the other track furniture are built by the generator.

For repairs that need more than a few faces, the `source` field in `props.json` names an alternate GLB in `Source/meshy/models`. `tracks/dusty_cactus.py` closes the cactus trunk and removes the broken ribs. The hut roof in Coconut Cove uses the planar repairs in `props.json`. Blender builds the larger structures, including the temples and the moving cranes.

### Textures

Every track has animated textures. Watch the stands in Stadium or the lights around the score in Pinball Palace. `Source/textures/flipbooks.py` builds the 16-frame sheets from the painted textures. Run `python3 Source/textures/flipbooks.py .` from the mod root to rebuild just the animations. Run the `flipbooks` step after `assets` to bind them in Unity.

Most ground, road, rock, snow, sand and sky textures are Meshy concept images. The newer ones (canyon walls and tops, the dirt, snow, sand and jungle road surfaces without wheel ruts, ice, the cave's ice, bark, planks, the avalanche gallery, the barn, the railway bed and the waterfall) were made with an image model, and `Source/textures/generated` holds them with their prompts in `prompts.json`. `Source/textures/process_textures.py` makes them tile, draws the kerb, checker, wood, rail and rope textures, lays the railway bed into the trail for the railroad surface, cuts the alpha of the decal textures, makes the blob-alpha copies of the fading ground textures and derives from each day sky its night sky and a sky for each weather the track offers. A night sky is twice the size of its day sky, so each star is a single faint texel instead of a white dot, and a snow sky has no painted flakes because the snowfall draws them. The pine and jungle tree bands and the single pine card are rendered from the prop models by `Source/blender/render_bands.py`. A mod build ships each texture's pixels as a loose file. Opaque textures are therefore JPEG files and cut-outs are palette PNG files. Only the decal textures are RGBA PNG files.

All tracks except Alpine Pass and Coconut Cove have a texture module of their own (`Source/textures/tracks/<track>.py`). It paints details such as the markings on the ruler in Sketchbook Sprint. The skies of Sketchbook Sprint, Firefly Fen, Pinball Palace and Thunderhead start from the paintings in `Source/textures/generated`. `process_textures.py <project> shared` processes the shared textures and `process_textures.py <project> <track>...` the named tracks.

### Music

Each track has a genre of its own that suits the place, as in the original Moorhuhn Kart games with their castle tango and wild west bluegrass.

| Track | Genre | Track | Genre |
| --- | --- | --- | --- |
| Tulip Valley | Jazz fusion with a saxophone | Ancient Greece | Greek folk with a bouzouki |
| Coconut Cove | Soca with steel drums | Scorpion Dungeon | Dark surf rock |
| Firefly Fen | Drum and bass | Dusty Gulch | Bluegrass |
| Alpine Pass | Alpine polka | To Moon and Back | Synthwave |
| Stadium | Samba with a brass band | Forest | Celtic folk |
| Pinball Palace | 1970s funk | Sketchbook Sprint | Pop punk |
| Cakelandia | Electro swing | Thunderhead | Power metal |
| North Pole | Christmas orchestra | The Junction | A dark drone without a beat |

All 16 songs are instrumental Suno v6 takes. `Source/music/suno/songs.json` lists the prompt and clip ID of each one, and the lossless downloads are next to it. The 2 times in `cut` mark the loop within the take. To find them for a new take, run `python3 loop_points.py <track> <downbeat seconds ...>` from `Source/music` with the downbeats from Suno's audio analysis. Then `python3 songs.py <track>` cuts the loop and masters it to Ogg Vorbis at −16 LUFS (−22 LUFS for The Junction) in the pack's `Music` folder.

### Sounds

The scripts in `Source/audio` synthesise looping mono effects with NumPy and SciPy, then master them to Ogg Vorbis. Each track has local sounds, from the crossing bell in Dusty Gulch to the sleigh bells on the frozen sea. All plank surfaces use `Tracks/Shared/Audio/mt_wood_rumble.ogg`. On a mover, set `soundAt` to the time in seconds when a sound should start in each cycle. Leave it out for a continuous loop that follows the mover. `the_junction_fracture.py` makes the crack heard by every driver and the local impacts.

### Triangles

| Part | Tulip Valley | Alpine Pass | Dusty Gulch | Coconut Cove |
| --- | --- | --- | --- | --- |
| Terrain and roads | 100,544 | 102,408 | 116,496 | 93,054 |
| Foliage cards | 140,688 | 22,400 | 26,060 | 57,610 |
| Barriers and bridge decks | 24,960 | 18,142 | 28,404 | 19,652 |
| Details | 20,794 | 38,034 | 84,947 | 71,610 |
| Mountains | 20,960 | 24,572 | 19,488 | 20,610 |
| Sky dome | 1,152 | 1,152 | 1,152 | 1,152 |
| Trains |  |  | 1,176 |  |
| Moving parts | 1,532 | 636 | 336 |  |
| Props | 408,413 (1,099) | 299,372 (654) | 240,051 (569) | 445,373 (758) |

| Part | Ancient Greece | Stadium | North Pole | To Moon and Back |
| --- | --- | --- | --- | --- |
| Terrain and roads | 101,338 | 95,280 | 86,022 | 206,052 |
| Foliage cards | 9,162 | 4,612 | 20,782 | 576 |
| Barriers and bridge decks | 8,070 | 11,904 | 11,684 | 38,118 |
| Details | 40,012 | 62,928 | 68,059 | 82,860 |
| Mountains | 20,750 | 20,962 | 24,416 | 24,020 |
| Sky dome | 1,152 | 1,152 | 1,152 | 3,840 |
| Regional sky |  |  |  | 3,840 |
| Moving parts | 440 | 11,592 | 2,952 | 192 |
| Props | 286,178 (581) | 173,347 (300) | 411,749 (606) | 164,891 (270) |

| Part | Cakelandia | Scorpion Dungeon | Forest | The Junction |
| --- | --- | --- | --- | --- |
| Terrain and roads | 128,602 | 73,124 | 93,202 | 94,752 |
| Foliage cards | 5,426 | 3,690 | 17,648 | 242 |
| Barriers and bridge decks | 15,592 | 15,430 | 16,520 | 22,976 |
| Details | 163,388 | 117,970 | 103,810 | 354,596 |
| Mountains | 25,552 | 26,882 | 24,654 |  |
| Sky dome | 1,152 | 1,152 | 1,152 | 2,944 |
| Moving parts | 1,300 | 1,582 | 1,612 | 6,784 |
| Props |  | 22,737 (39) |  |  |

| Part | Sketchbook Sprint | Firefly Fen | Pinball Palace | Thunderhead |
| --- | --- | --- | --- | --- |
| Terrain and roads | 140,612 | 118,844 | 121,504 | 46,892 |
| Foliage cards and inserts | 40 | 43,392 | 3,830 | 43,200 |
| Barriers and bridge decks | 13,984 | 28,902 | 12,334 | 27,658 |
| Details | 76,232 | 76,354 | 52,438 | 56,180 |
| Mountains |  | 27,166 |  |  |
| Sky dome | 1,152 | 1,152 | 1,152 | 1,152 |
| Moving parts | 1,980 | 3,636 | 1,608 | 2,036 |

The Low preset budget (`DeviceProfile.LowEndPc`) is 110 SetPass calls, 500,000 triangles and 500 particles per frame. The counts above include meshes outside the camera view. The `cullBelow` entries in a track's recipe set the screen height below which Unity hides small props. Alpine Pass hides distant pines below 4% and boulders below 2.2% of screen height. Moving parts count the source meshes once. The 34 hens in Stadium use 102,476 triangles across all their instances.

`Track.unity["renderDistance"]` sets where the fog closes completely, in metres of the finished track. It starts to close at 70% of that distance. The `extras` step puts scenery chunks and moving models on the Scenery layer, and the race camera skips those beyond the distance on every graphics preset. Tulip Valley uses 450 m, Firefly Fen 260 m, Pinball Palace 320 m, Thunderhead 380 m and To Moon and Back 600 m. The ground, the mountains and other large meshes are always drawn, because the sky would show through the gap they leave. So are meshes without fog, such as the surface of the Moon. The player's render distance setting scales the distance to 75% on Low, 100% on Medium and 150% on High. `cullGround` skips distant ground as well. Use it only where nobody can see across the gap, as in To Moon and Back and The Junction. The Junction has no `renderDistance`. Its `panoramaFog` fades the islands into the current sky from 85 to 150 m, and the camera stops drawing there. Each gate uses the sky on its far side.

An empty strip separates the city from the Moon. Each world has its own depth shell. `MHK/Horizon` samples the panorama by viewing direction, so the sky stays put as you drive. A second camera draws only the part of the destination visible through each opening. It clips at the exit plane until the driving camera can see entirely through the gate. A kart that straddles the opening appears on both sides. On Low, the largest nearby gate shows a live view. Smaller and distant openings use the view baked by `preview`. Older clients have a bridge across the strip.

The StandaloneOSX build has 291.4 MB of asset bundles and 126.3 MB of loose textures and audio.

## License

MIT. The game assets belong to their respective owners. Contact me if any asset needs to come down.

