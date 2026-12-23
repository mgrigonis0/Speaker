"""wd1: lines for TRYING changes on (rich in t d n ch j sh th). Never report these as new lines."""
LINES = {'d1': 'tell the teacher that the tide is turning', 'd2': 'do not doubt the children at the door', 'd3': 'just a touch of ginger in the tea',
         'd4': 'down the dusty road to the old town', 'd5': 'she chose a chain and a golden watch', 'd6': 'they danced all day and they jumped at dawn'}
LINES.update({'d7': 'the shadow of the ship was on the shore', 'd8': 'a jealous judge will change the major rule', 'd9': 'which child will reach the church by march',
              'd10': 'give me a very good reason to leave', 'd11': 'yesterday we heard you were away', 'd12': 'violet flowers fell over the valley'})
# the second set for judging only (written 2026-12-22 18:50, before any change after the tongue tip was tried); reported as 'check lines'
CHECK = {'c1': 'the children washed the dishes after lunch', 'c2': 'january showers never touch the ground', 'c3': 'he took a chance and jumped across the ditch', 'c4': 'your shoes are shining underneath the chair',
         'c5': 'today the doctor visited my mother', 'c6': 'every version of the story was different', 'c7': 'five yellow leaves were floating on the water', 'c8': 'the baker gave me bread and butter'}
CHECK.update({'c9': 'wild winds will wake the quiet world', 'c10': 'once we wandered by a long white wall'})   # w, written before any w candidate was checked
LINES.update({'d13': 'we were walking in the warm wind', 'd14': 'why would we wait another week', 'd15': 'the others gather with their father there', 'd16': 'did daddy find the dog in the garden today'})
# wd2, the large practice set (written 2026-12-23, after search h): everyday song-like lines. First used once as an unseen test of f_cp, from then on practice. Never report as new lines.
EXTRA = dict(('e%d' % (i + 1), t) for i, t in enumerate('''the sun comes up behind the hill
i left my heart beside the sea
tell me all the secrets that you keep
a little bird is singing in the tree
hold my hand and never let me go
the rain is falling softly on the roof
we danced together underneath the moon
nobody knows the trouble i have seen
bring the bottle back before the night
her blue eyes looked across the empty room
i will be waiting when the summer ends
the city lights are burning far away
take me home along the country road
every little step will bring you closer
she sells flowers at the corner store
my father built a boat of cedar wood
silver stars are dancing on the lake
please forgive me for the things i said
the old clock ticks above the kitchen door
i can hear the thunder in the distance
come and sit with me beside the fire
he lost his keys and could not find the car
the river runs beneath the broken bridge
all the people gathered in the square
you were always on my mind tonight
green fields are rolling to the ocean
the baby sleeps inside a wooden cradle
write a letter to your oldest friend
snow is falling on the silent town
i never thought that i would love again
the horses gallop through the open gate
sing it louder so that they can hear
a candle flickers in the darkened hall
we could be happy if we only tried
the teacher smiled and closed the heavy book
my shoes are full of water and of sand
good morning sleepy head it is a new day
she wrapped the present in a yellow ribbon
the captain steers us safely through the storm
do you remember how we used to laugh'''.split('\n')))
LINES.update(EXTRA)
