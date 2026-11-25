"""Second performed pose for each speaking portrait, in the same plate order."""

from art_cast_closeups import closeup_scenes
from art_city_visitors import annual_turns, kit_closeup


def turn_scenes():
    yield "kit-turn", kit_closeup(turned=True)
    yield from closeup_scenes(turned=True)
    yield from annual_turns()
