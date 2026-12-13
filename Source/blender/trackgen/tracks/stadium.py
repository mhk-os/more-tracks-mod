# myoo-ignore: comments-in-file-header
"""Stadium: the cup final in a big football stadium, with the city round it.

The main loop runs clockwise round the stadium seen from above, and the city part of it in a lobe to the west. The grid
stands on the fan mile, a tiled boulevard open to the plaza on both sides with tents, food trucks, team buses and the
giant inflatable mascot. The road climbs the ramp of the multi-storey car park east of it, crosses its top deck and
jumps off its far edge onto the stadium's concourse, a deck on stilts round the outside of the bowl. It runs east
along the concourse past kiosks and scarf stands, round the north-east of the bowl, and spirals down along it to the
ground. Through the players' tunnel under the south-east stand it comes out onto the red running track round the pitch
in the middle of the match, and runs round the south straight and the west bend. The pitch route cuts across the grass
between the players instead, under the giant ball as it flies across. Out through the tunnel under the west
stand, the road passes the giant trophy on its island in the trophy plaza and runs on a green tartan path through the
training ground through a pair of goals defended by flapping keepers, round the clubhouse and past the club museum.
A shuttle shares the boulevard's fast lane. The road crosses the river on the red arch bridge by the TV tower,
dives under the tram station, dodges a stray ball on the old town's cobbles and comes back
to the fan mile through alternating team boost gates between fan fences and crowds.
"""
import numpy as np

from ..track import JumpSpec, RoadSpec, Track, WaterSpec
from . import stadium_bowl, stadium_city, stadium_drills, stadium_movers
from .stadium_plan import (A, CONCOURSE, DECK, FLOOR, GROUND, HARBOUR, R0, RIVER, RIVER_HALF, TRAM_X, WATER_LEVEL, in_club,
                           offset, oval, park)


def ring(angles, off: float, heights, half: float) -> list:
    return [(*oval(a, off), float(h), half) for a, h in zip(angles, heights)]


C = R0 + CONCOURSE
LAYOUT = (
    # The fan mile, heading east to the car park.
    (-1010, 40, FLOOR, 7.5), (-960, 92, FLOOR, 7.5), (-890, 128, FLOOR, 7.5), (-800, 146, FLOOR, 7.5),
    (-700, 152, FLOOR, 7.5), (-610, 150, FLOOR, 7.5),
    # Up the car park's ramp to its top deck.
    (-540, 150, 0.8, 7.0), (-480, 150, 4.0, 7.0), (-420, 150, 8.0, 7.0), (-360, 150, DECK, 7.0),
    (-290, 150, DECK, 7.5), (-220, 150, DECK, 7.5), (-160, 150, DECK, 7.5),
    # Over the jump onto the concourse and east round the stadium, spiralling down along the bowl.
    (-80, C, DECK, 7.0), (0, C, DECK, 7.0), (A, C, DECK, 7.0),
    *ring((60, 30, 5, -20, -40), CONCOURSE, (DECK, DECK, 10.0, 6.5, 2.5), 7.0),
    # Into the players' tunnel and onto the running track.
    (150, -120, 0.7, 7.0), (120, -118, FLOOR, 7.0), (92, -99, FLOOR, 7.0), (62, -82, FLOOR, 7.0),
    (28, -76.5, FLOOR, 7.5), (-10, -R0, FLOOR, 7.5), (-A, -R0, FLOOR, 7.5),
    *ring((240, 210, 182), 0.0, (FLOOR,) * 3, 7.5),
    # Out through the opposite tunnel.
    (-153, 22, FLOOR, 7.0), (-168, 40, FLOOR, 7.0), (-190, 60, FLOOR, 7.0), (-230, 78, FLOOR, 7.0),
    # West past the training pitches and round them.
    (-300, 82, FLOOR, 7.5), (-370, 66, FLOOR, 7.5), (-422, 26, FLOOR, 7.5), (-445, -40, FLOOR, 7.5),
    (-452, -120, FLOOR, 7.5), (-430, -196, FLOOR, 7.5), (-360, -230, FLOOR, 7.5), (-280, -246, FLOOR, 7.5),
    (-226, -284, FLOOR, 7.5), (-236, -342, FLOOR, 7.5), (-300, -372, FLOOR, 7.5), (-400, -376, FLOOR, 7.5),
    (-500, -370, FLOOR, 7.5), (-570, -378, FLOOR, 7.5),
    # Over the river bridge and under the tram station.
    (-640, -388, FLOOR, 7.5), (-740, -400, FLOOR, 7.5),
    # City streets back to the fan mile.
    (-830, -394, FLOOR, 7.0), (-880, -352, FLOOR, 7.0), (-896, -282, FLOOR, 7.0), (-935, -236, FLOOR, 7.0),
    (-1000, -228, FLOOR, 7.0), (-1052, -192, FLOOR, 7.0), (-1068, -120, FLOOR, 7.0), (-1062, -40, FLOOR, 7.0),
)
MAIN = [(x, y, z) for x, z, y, _ in LAYOUT]
WIDTHS = tuple(half for *_, half in LAYOUT)
# The pitch route leaves the running track's south straight and crosses the grass diagonally between the players,
# behind the west goal, to the west bend. It lies flush in the pitch, the grass being its surface.
PITCH_ROUTE = [(22, FLOOR, -76.5), (-1, GROUND, -73), (-23, GROUND, -61), (-48, GROUND, -44),
               (-84, GROUND, -29), (-110, GROUND, -17), (-132, GROUND, -3), (-150, FLOOR, 18)]
JUMP = (-118.0, 150.0)


class Stadium(Track):
    name = "stadium"
    title = "Stadium"
    prefix = "SD"
    terrain_min = (-1152.0, -564.0)
    terrain_size = (1500.0, 948.0)
    centre = (-400.0, -90.0)
    sky_radius = 1500.0
    road_blend = 14.0
    roads = (RoadSpec("Main", MAIN, 7.5, 2.0, zone="city", widths=WIDTHS),
             RoadSpec("Pitch", PITCH_ROUTE, 7.0, 1.0, zone="pitch", route="Route 1 (pitch)"))
    finish_at = (-800.0, 146.0)
    zones = (("Main", (-1010.0, 40.0), (-560.0, 150.0), "fanmile"),
             ("Main", (-560.0, 150.0), (-360.0, 150.0), "parkramp"),
             ("Main", (-360.0, 150.0), (-93.0, 150.0), "parkdeck"),
             ("Main", (-93.0, 150.0), oval(5, CONCOURSE), "concourse"),
             ("Main", oval(5, CONCOURSE), oval(-34, CONCOURSE), "descent"),
             ("Main", oval(-34, CONCOURSE), (137.0, -121.0), "apron"),
             ("Main", (137.0, -121.0), (78.0, -90.0), "tunnel"),
             ("Main", (78.0, -90.0), (-155.0, 26.0), "track"),
             ("Main", (-155.0, 26.0), (-193.0, 62.0), "tunnel"),
             ("Main", (-193.0, 62.0), (-433.0, 5.0), "plaza"),
             ("Main", (-247, 81), (-365, 68), "island"),
             ("Main", (-433.0, 5.0), (-300.0, -372.0), "training"),
             ("Main", (-300.0, -372.0), (-520.0, -371.0), "boulevard"),
             ("Main", (-520.0, -371.0), (TRAM_X + 30.0, -399.0), "quay"),
             ("Main", (-528, -372), (-596, -382), "esplanade"),
             ("Main", (TRAM_X + 30.0, -399.0), (TRAM_X - 30.0, -399.0), "underpass"),
             ("Main", (TRAM_X - 30.0, -399.0), (-975.0, -228.0), "oldtown"),
             ("Main", (-975.0, -228.0), (-1010.0, 40.0), "fanstreet"))
    jumps = (JumpSpec("Main", JUMP, gap=7.5, lip=1.2, ramp=12.0, drop=1.0, width=40.0),)
    # Under the jump's gap the ground is not raised to the decks, a street runs there.
    waters = (WaterSpec("JumpGap", [(JUMP[0], 0, 100.0), (JUMP[0], 0, 200.0)], 10.0, 6.0, GROUND - 0.6, GROUND, material=""),
              WaterSpec("River", RIVER, RIVER_HALF, 6.0, -3.4, WATER_LEVEL),
              WaterSpec("Harbour", HARBOUR, 46.0, 8.0, -3.4, WATER_LEVEL))
    stilt_zones = ("parkramp", "parkdeck", "concourse", "descent", "ramp")
    deck_zones = ("bridge",)
    surfaces = {"city": "Asphalt", "fanmile": "Plaza", "parkramp": "ParkDeck", "parkdeck": "ParkDeck", "ramp": "ParkDeck",
                "concourse": "Concourse", "descent": "Concourse", "apron": "Concourse", "tunnel": "Asphalt",
                "track": "Track", "pitch": "Pitch", "plaza": "Granite", "training": "Tartan", "boulevard": "Asphalt",
                "island": "Granite", "esplanade": "Promenade",
                "quay": "Promenade", "underpass": "Asphalt", "oldtown": "Cobble", "fanstreet": "FanRoad", "bridge": "Asphalt",
                "bridge_deck": "Concrete", "bridge_walk": "Concrete"}
    surface_tiles = {"Plaza": 6.0, "Pitch": 8.0, "Cobble": 2.6, "Granite": 7.0, "Promenade": 5.0}
    surface_across = {"Asphalt": 14.0, "ParkDeck": 12.0, "Concourse": 10.0, "Track": 10.0, "Tartan": 10.0, "FanRoad": 16.0}
    surface_physics = {"Pitch": "Dirt"}
    runoff_physics = "Road"
    runoff_zone_physics = {"training": "Grass"}
    ground_physics = {"Pitch": "Dirt", "Meadow": "Grass", "Grass": "Grass"}
    dust_colours = {"Dirt": (0.42, 0.62, 0.3, 0.8), "Grass": (0.42, 0.6, 0.3, 0.8)}
    fade_surfaces = ("Asphalt", "Plaza", "Track", "Cobble", "Granite", "Tartan", "Promenade", "FanRoad")
    # stadium_streets draws the iron railing on the bridge approaches, the bollards and the fan fences.
    barrier_styles = {"city": "rail", "fanmile": "none", "parkramp": "wall", "parkdeck": "wall", "ramp": "wall",
                      "concourse": "wall", "descent": "wall", "apron": "wall", "tunnel": "wall", "track": "wall",
                      "training": "fence", "boulevard": "rail", "quay": "none", "underpass": "wall",
                      "oldtown": "none", "fanstreet": "none", "bridge": "rail", "country": "rail"}
    runoff_zones = {"bridge": 0.9, "fanmile": 2.5, "parkramp": 0.6, "parkdeck": 0.8, "concourse": 0.8, "descent": 0.8,
                    "apron": 0.8, "tunnel": 0.8, "track": 2.0, "underpass": 0.8, "plaza": 2.5, "training": 1.6, "quay": 1.6,
                    "island": 2.5, "esplanade": 1.6, "oldtown": 1.2, "fanstreet": 1.2}
    # The broadest part of the plaza wraps behind the cup to the practice net.
    open_zones = {"fanmile": 46.0, "pitch": 75.0, "plaza": 46.0, "island": 71.0, "esplanade": 45.0}
    line_widths = {"pitch": 8.0}
    flush_zones = ("pitch",)
    runoff_surfaces = {"track": "TrackApron", "tunnel": "Concrete", "apron": "Concrete", "fanmile": "Pavement", "training": "Grass",
                       "quay": "Promenade", "esplanade": "Promenade", "oldtown": "Cobble", "plaza": "Granite", "island": "Granite"}
    curb_zones = ("city", "boulevard", "fanstreet")
    shoulder_zones = ()
    gutter_zones = ("city", "boulevard", "underpass", "oldtown", "fanstreet")
    tinted_surfaces = ("Plaza", "Asphalt", "Cobble", "Granite", "Promenade", "FanRoad", "Tartan")
    bridge_piers = "stone"
    gantry_post = "Steel"
    ground_materials = ("Pavement", "Pitch", "Meadow", "Grass")
    ground_tiles = {"Pavement": 8.0, "Meadow": 10.0, "Grass": 9.0}
    ground_fades = ("Meadow",)
    runoff_material = "Pavement"
    mountains = {"peak": (36, 80), "hills": (8, 18), "snow": 10000, "foot": "Meadow", "rock": "Meadow", "snow_mat": "Meadow",
                 "forest": ("Skyline", 0.93, 400, (26, 44), 900)}
    unity = {
        "sky": "sd_sky", "sun": [36, 235, 0], "sunColor": [1.0, 0.9, 0.76], "sunIntensity": 1.3,
        "fill": [30, 60, 0], "fillColor": [0.72, 0.8, 1.0], "fillIntensity": 0.19,
        "ambientSky": [0.66, 0.74, 0.9], "ambientEquator": [0.78, 0.72, 0.66], "ambientGround": [0.42, 0.4, 0.38],
        "fog": [0.9, 0.84, 0.78], "fogDensity": 0.0007, "killHeight": -4.0,
    }

    def natural(self, xz: np.ndarray) -> np.ndarray:
        """The flat city."""
        return np.full(len(xz), GROUND)

    def tint(self, xz: np.ndarray, heights: np.ndarray) -> np.ndarray:
        """Paving and lawns in soft lighter and darker patches, the pitch even."""
        x, z = xz[:, 0], xz[:, 1]
        n = (np.sin(x / 31.0 + 0.4) * np.cos(z / 27.0 - 0.7) + 0.6 * np.sin(x / 11.0 - z / 13.0 + 1.3)) / 1.6
        b = np.where(offset(xz) < 0.0, 1.0, 0.93 + 0.06 * n)
        return np.clip(np.stack([b, b * 0.99, b * 0.97], 1), 0, 1)

    def ground(self, world, centres, heights, normals) -> np.ndarray:
        """The pitch inside the running track, the training ground's lawn, the park round the harbour and the river's
        banks in meadow, paving everywhere else."""
        out = np.zeros(len(centres), int)
        shore = np.min([w.distance(centres) - w.spec.half for w in world.waters if w.spec.material], axis=0)
        out[(park(centres) > 0) | (shore < 18.0)] = 2
        out[in_club(centres)] = 3
        # The paved walk between the hedge and the practice net continues behind the trophy.
        x, z = centres.T
        out[(x > -380) & (x < -270) & (z > 10) & (z <= 40)] = 0
        out[offset(centres) < 0.0] = 1
        return out

    def ground_uv(self, slot: int, p: np.ndarray, n: np.ndarray) -> tuple:
        if slot == 1:
            return stadium_bowl.pitch_uv(p[0] * self.size, p[2] * self.size)
        tile = {0: 8.0, 2: 10.0, 3: 9.0}[slot]
        return p[0] / tile, p[2] / tile

    def decorate(self, ctx) -> None:
        stadium_movers.build(ctx)
        stadium_bowl.build(ctx)
        stadium_city.build(ctx)
        stadium_drills.build(ctx)
        # The floodlights light the bowl and the lamps light the tunnels and streets. Big meshes of many small parts
        # stay out of the bake, where they would take the roads' lightmap resolution.
        ctx.layout["lighting"] = {
            "minimum": 0.11, "sunShadowStrength": 0.78, "indirectIntensity": 0.86,
            "unbaked": "Buildings*|Crowd*|ParkedCars*|FanMile*",
            "emitters": [
                {"label": "Floodlight", "objectPattern": "Floodlights*", "materialPattern": "SD_FloodLamp*",
                 "glowColor": [0.79, 0.91, 1.0], "glowBake": 4, "lights": "Spot", "lightColor": [0.65, 0.81, 1.0],
                 "lightIntensity": 5.0, "lightRange": 88, "offset": 1.0, "mergeDistance": 14},
                {"label": "Tunnel lamp", "objectPattern": "Tunnels*", "materialPattern": "SD_TunnelLamp*",
                 "glowColor": [1.0, 0.73, 0.46], "glowBake": 3, "lights": "None"},
                {"label": "Underpass lamp", "objectPattern": "TramViaduct*", "materialPattern": "SD_TunnelLamp*",
                 "glowColor": [0.73, 0.92, 1.0], "glowBake": 4, "lights": "Point", "lightColor": [0.42, 0.8, 1.0],
                 "lightIntensity": 2.4, "lightRange": 8, "offset": 0.4, "mergeDistance": 5},
                {"label": "Street lamp", "objectPattern": "StreetLamps*", "materialPattern": "SD_StreetLamp*",
                 "glowColor": [1.0, 0.9, 0.7], "glowBake": 4, "lights": "Point", "lightColor": [1.0, 0.88, 0.68],
                 "lightIntensity": 1.5, "lightRange": 12, "offset": 0.6, "mergeDistance": 3},
                {"label": "Quay lantern", "objectPattern": "Quay*", "materialPattern": "SD_Lantern*",
                 "glowColor": [1.0, 0.86, 0.6], "glowBake": 4, "lights": "Point", "lightColor": [1.0, 0.84, 0.6],
                 "lightIntensity": 1.2, "lightRange": 9, "offset": 0.5, "mergeDistance": 3},
                {"label": "Old town lantern", "objectPattern": "OldTown*", "materialPattern": "SD_Lantern*",
                 "glowColor": [1.0, 0.86, 0.6], "glowBake": 4, "lights": "Point", "lightColor": [1.0, 0.84, 0.6],
                 "lightIntensity": 1.2, "lightRange": 9, "offset": 0.5, "mergeDistance": 3},
                {"label": "Screen", "objectPattern": "Screens*", "materialPattern": "SD_Scoreboard*",
                 "glowColor": [0.8, 0.85, 1.0], "glowBake": 2, "lights": "None"},
                {"label": "TV tower", "objectPattern": "TVTower*", "materialPattern": "SD_TowerWindow*",
                 "glowColor": [1.0, 0.9, 0.7], "glowBake": 2, "lights": "None"},
            ],
        }


TRACK = Stadium()
