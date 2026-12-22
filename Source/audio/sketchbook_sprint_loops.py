# myoo-ignore: comments-in-file-header
"""Four desk sounds: scribbling lead, page flaps, drops in the paint box and rolling erasers."""
import numpy as np

from sfx import band_noise, burst, filtered, finish, partials, place, samples, times, wobble


def paper(rng: np.random.Generator) -> np.ndarray:
    """The edge of a stiff page flutters, snaps over and settles."""
    n = samples(4.5)
    audio = .06*band_noise(n, 105, 1290, rng, -2.3)*wobble(n, [1, 4], .21, rng)
    for i in range(3):
        start = i*1.5
        turn = filtered(burst(.85, 5, rng, .16), 'bandpass', [360, 6300])
        place(audio, turn, start, 1.5)
        for k in range(11):
            at = start+.06*k+.0037*k*k
            flap = partials(.21, [(83+5*k, .19, 34), (175+12*k, .36, 45), (590-9*k, .1, 39)])
            place(audio, flap+filtered(burst(.21, 33, rng), 'lowpass', 2400), at, .86-.065*k)
    return audio


def pencil(rng: np.random.Generator) -> np.ndarray:
    """Uneven back-and-forth shading punctuated by a pencil tap on the desk."""
    audio = np.zeros(samples(6))
    for start, count in ((.1, 6), (1.84, 11), (4.38, 5)):
        place(audio, partials(.4, [(291, .3, 32), (684, .14, 33), (1680, .13, 50)]), start)
        for k in range(count):
            n = samples(rng.uniform(.09, .18))
            stroke = band_noise(n, 920, 6600, rng, -3)*(.17+.017*(k%2))
            place(audio, stroke*np.sin(np.arange(n)*np.pi/n)**.7, start+.18*k)
    return audio


def drops(rng: np.random.Generator) -> np.ndarray:
    """Paint falls into the tin. Each plop leaves two quieter bubbles."""
    audio = np.zeros(samples(4.6))
    for start in (.2, .88, 2.64, 3.28, 3.54):
        for i in range(3):
            t = times(samples(.31))
            pitch = rng.uniform(185, 344)*(1+.57*i)
            bubble = np.sin(2*np.pi*pitch*t*(1+5*t))*np.exp(-22*t)
            place(audio, bubble+filtered(burst(.31, 25, rng), 'bandpass', [540, 3100]), start+.084*i, .4**i)
    return audio


def rubber(rng: np.random.Generator) -> np.ndarray:
    """The rub gets louder at mid-stroke. Squeak against the card on each reversal."""
    n = samples(3.6)
    t = times(n)
    roll = abs(np.sin(2*np.pi*t/3.6))
    audio = roll*(.15*band_noise(n, 75, 265, rng)+.08*band_noise(n, 350, 3700, rng, -4))
    for start in (0, 1.8):
        u = times(samples(.27))
        squeak = np.sin(2*np.pi*(427*u+810*u*u)+.45*np.sin(134*u))*np.sin(np.pi*u/.27)**3
        place(audio, squeak, start-.1, .2)
        place(audio, partials(.26, [(142, .36, 30), (252, .26, 47)]), start)
    return audio


if __name__ == '__main__':
    rng = np.random.default_rng(907)
    folder = 'Tracks/moretracks_sketchbook_sprint/Audio'
    for name, make, loudness in (('flutter', paper, -24), ('sketch', pencil, -26), ('paint', drops, -25), ('erase', rubber, -22)):
        finish(make(rng), f'{folder}/sk_{name}.ogg', loudness)
