"""Picture lock, in seconds. The last image in a card is always the player's to discover."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Shot:
    start: float
    source: str
    camera: tuple = (.50, .50, 1.02, .51, .50, 1.09)
    treatment: str = ''
    line: str = ''
    credit: str = ''
    text_at: float = 0.0
    edge: str = ''


# Coordinates are the subject's center in the source, followed by its magnification.
SHOTS = [
    Shot(0, 'arrival.0', (.65,.45,2.02,.63,.46,1.56), 'focus', edge='opening'),
    Shot(4.25, 'crossing.1', (.70,.36,1.61,.66,.40,1.36), 'shadow', 'One white tip has a little red L.', text_at=.48),
    Shot(9, 'arrival.1', (.60,.49,1.34,.62,.50,1.11), 'glass'),
    Shot(12, 'film.club', treatment='film', credit='VESPER   /   02:17'),
    Shot(16.25, 'arrival.3', (.50,.48,1.04,.62,.46,1.36), 'stairs'),
    Shot(20, 'card.premise', line='You work the coat check\ndownstairs.', credit='EVERY FRIDAY FOR A YEAR'),
    Shot(24.25, 'live.ella-armful', (.50,.52,1.02,.53,.49,1.10), 'actor'),
    Shot(27, 'hands.0', (.56,.46,1.45,.54,.46,1.12), 'shadow'),
    Shot(28, 'film.ticket', treatment='film'),
    Shot(32, 'live.hook-commit', treatment='rack'),
    Shot(34.5, 'n.117', (.56,.52,1.35,.47,.53,1.55), 'native'),
    Shot(36, 'live.coat-slip', (.50,.60,1.02,.52,.62,1.08), 'actor'),
    Shot(38.25, 'n.239', (.38,.52,1.18,.49,.49,1.25), 'native', credit='DAY 1'),
    Shot(41, 'electrician.0', (.57,.49,1.05,.58,.43,1.16), 'stage', '“My wife says I dance like\na table being measured.”', 'THE ELECTRICIAN', .22),
    Shot(46.3, 'inside.0', (.55,.51,1.12,.55,.47,1.35), 'shadow'),
    Shot(49.25, 'n.13', (.56,.56,1.11,.48,.47,1.24), 'photo', 'Would you put the photograph back?', text_at=.22),
    Shot(53.3, 'live.regular-stub', (.51,.48,1.03,.53,.48,1.08), 'regular'),
    Shot(55, 'hands.1', (.56,.56,1.29,.55,.51,1.05), 'dawn', credit='ROOM SIX'),
    Shot(58.75, 'n.171', (.52,.44,1.04,.60,.45,1.14), 'paper', 'One week, paid.\nThe ink’s damp.', text_at=.18),
    Shot(62.5, 'hands.1', (.77,.64,1.70,.67,.56,1.35), 'shadow', 'REN slips onto the ring beside\nthe key to number six.', text_at=.4),
    Shot(67, 'hands.2', (.45,.56,1.23,.58,.49,1.09), 'shadow'),
    Shot(69.75, 'live.nell-sign', (.48,.52,1.04,.53,.50,1.15), 'sign'),
    Shot(73.25, 'n.183', (.47,.41,1.1,.44,.43,1.2), 'native', '“That N on Nell’s sign.', 'KIT', .06),
    Shot(76, 'n.219', (.54,.53,1.40,.45,.52,1.13), 'native', 'Same one on the NORTH ferry.”'),
    Shot(78.25, 'hands.3', (.52,.46,1.05,.62,.42,1.21), 'stage'),
    Shot(81, 'n.137', (.51,.60,1.04,.49,.53,1.12), 'native', 'Three sounds to call the room in.', text_at=.02),
    Shot(83.5, 'n.137', (.22,.58,2.35,.22,.62,2.15), 'beat', credit='BELL'),
    Shot(85, 'n.137', (.49,.58,2.28,.49,.60,2.06), 'beat', credit='PUNCH'),
    Shot(86.5, 'n.137', (.79,.61,2.40,.78,.59,2.15), 'beat', credit='ZIP'),
    Shot(88, 'n.142', (.48,.49,1.05,.52,.44,1.17), 'native'),
    Shot(90, 'inside.1', (.49,.50,1.14,.54,.48,1.03), 'stage'),
    Shot(92.5, 'live.morning-floor', (.48,.50,1.09,.57,.48,1.17), 'dance'),
    Shot(95, 'hands.3', (.68,.51,1.46,.60,.44,1.18), 'stage', '“The whole back row\ncame in together.”', 'MIRI', .25),
    Shot(100, 'n.113', (.63,.48,1.06,.55,.48,1.17), 'native'),
    Shot(102.25, 'live.val-shoes', (.48,.51,1.00,.51,.50,1.09), 'actor'),
    Shot(104.75, 'n.242', (.50,.52,1.15,.50,.51,1.20), 'native'),
    Shot(106.25, 'n.243', (.50,.51,1.20,.50,.50,1.13), 'native'),
    Shot(108.25, 'n.143', (.51,.53,1.04,.52,.48,1.14), 'native'),
    Shot(110.5, 'film.road', treatment='film'),
    Shot(113.75, 'n.169', (.54,.52,1.05,.57,.56,1.16), 'native'),
    Shot(116, 'crossing.0', (.49,.50,1.30,.49,.52,1.09), 'rain'),
    Shot(119.5, 'n.240', (.45,.53,1.12,.49,.47,1.2), 'native', credit='DAY 260'),
    Shot(122.5, 'electrician.1', (.65,.45,1.10,.68,.44,1.20), 'shadow'),
    Shot(126, 'crossing.1', (.59,.44,1.15,.64,.41,1.37), 'shadow'),
    Shot(128.75, 'n.240', (.47,.36,1.90,.49,.36,1.66), 'native'),
    Shot(131, 'electrician.1', (.67,.44,1.18,.64,.46,1.04), 'shadow', '“That red one’s for my wife.”', 'THE ELECTRICIAN', .12),
    Shot(134.5, 'electrician.2', (.54,.47,1.10,.54,.46,1.03), 'rain', '“She gets the last boat in.”', text_at=.20),
    Shot(138.75, 'film.ferry', treatment='film'),
    Shot(144.75, 'electrician.3', (.60,.51,1.18,.50,.51,1.04), 'shadow'),
    Shot(147.5, 'inside.3', (.49,.50,1.08,.53,.51,1.22), 'dawn'),
    Shot(150.5, 'card.year', line='On the last Friday,\nyou bring your own coat.', credit='DAY 365'),
    Shot(155, 'crossing.3', (.63,.55,1.12,.54,.52,1.30), 'glass'),
    Shot(158, 'live.closing-counter', (.50,.60,1.04,.52,.63,1.12), 'native'),
    Shot(159.5, 'crossing.2', (.52,.53,1.08,.55,.51,1.18), 'shadow', '“One coat.\nI’d like a ticket, please.”', 'REN', .25),
    Shot(165.5, 'n.244', (.53,.44,1.38,.58,.48,1.10), 'ticket'),
    Shot(171, 'card.title', treatment='title'),
]
DURATION = 180
