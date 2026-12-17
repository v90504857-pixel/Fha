"""Sprite variants used by the shots (kind -> list of (pose, expr, talk)).
tools/make_sprites.py draws every entry to assets/sprites/<kind>__<pose>-<expr>[-t].png
Add a line here when a shot needs a new pose/expression."""
V = lambda *a: [tuple(x) + (False,) * (3 - len(x)) for x in a]
SPRITES = {
 'husband':  V(('down','calm'), ('hold','grin'), ('hold','smirk'), ('wave','worry'), ('up','scared'), ('hold','scared'),
               ('head','scared'), ('hold','sleepy'), ('chest','grin'), ('up','grin'), ('dig','grin'), ('chest','scared')),
 'wife':     V(('down','calm'), ('hold','worry'), ('chest','worry'), ('dig','angry'), ('dig','grin'), ('hold','grin'),
               ('down','smirk'), ('writ','worry'), ('chest','smirk'), ('hold','smirk'), ('down','worry'), ('dig','worry')),
 'doctor':   V(('drag','scared'), ('hold','smirk'), ('shrug','smirk'), ('writ','smirk'), ('writ','smirk',True), ('shrug','smirk',True),
               ('hold','angry')),
 'neighbor': V(('chest','sleepy'), ('shrug','calm'), ('shrug','calm',True), ('hold','scared'), ('up','scared'), ('down','calm'),
               ('chest','scared'), ('shrug','worry')),
 'f1':       V(('pointr','angry'), ('pointr','angry',True), ('hold','angry'), ('up','angry'), ('down','calm'), ('shrug','worry'),
               ('hold','worry'), ('up','worry')),
 'f2':       V(('pointl','angry'), ('pointl','angry',True), ('drag','angry'), ('hold','angry'), ('down','calm'), ('shrug','worry'),
               ('hold','worry'), ('up','angry')),
 'f3':       V(('hold','angry'), ('up','angry'), ('down','calm'), ('shrug','worry'), ('hold','worry'), ('writ','angry'), ('down','worry')),
 'f4':       V(('drag','angry'), ('hold','angry'), ('up','angry'), ('down','calm'), ('shrug','worry'), ('hold','worry'), ('writ','angry'),
               ('up','worry')),
}
# head-only close-ups (cell shows just the head, drawn big)
CLOSEUPS = {'wife': [('worry', False), ('worry', True), ('calm', False)], 'doctor': [('smirk', False), ('smirk', True)]}
CELL = (256, 384)        # logical cell size of a full-body sprite
FULL_SCALE = 3           # pixel multiplier (cell = 768 x 1152 px)
