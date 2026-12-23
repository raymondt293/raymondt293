"""Draws the profile art: avatar.png, banner.gif and banner.png. Needs Pillow and numpy."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
K = 8                    # supersample factor for clean pixel edges

def canvas(w, h):
    global W, H, cv, al
    W, H, cv, al = w, h, np.zeros((h, w, 3), np.uint8), np.zeros((h, w), bool)
def mask(fn):
    im = Image.new("L", (W*K, H*K)); fn(ImageDraw.Draw(im))
    return np.asarray(im.resize((W, H), Image.BOX)) >= 128
def curve(pts, t=0.5):   # closed Catmull-Rom; a point with a 3rd value is a sharp corner
    out, n = [], len(pts)
    for i in range(n):
        p0, p1, p2, p3 = (pts[(i+j) % n] for j in (-1, 0, 1, 2))
        a = [0 if len(p1) > 2 else t*(p2[d]-p0[d]) for d in (0, 1)]
        b = [0 if len(p2) > 2 else t*(p3[d]-p1[d]) for d in (0, 1)]
        for s in np.linspace(0, 1, 12, endpoint=False):
            h = (2*s**3-3*s**2+1, s**3-2*s**2+s, -2*s**3+3*s**2, s**3-s**2)
            out.append(tuple((h[0]*p1[d]+h[1]*a[d]+h[2]*p2[d]+h[3]*b[d])*K for d in (0, 1)))
    return out
def shape(pts): return mask(lambda d: d.polygon(curve(pts), fill=255))
def poly(pts): return mask(lambda d: d.polygon([(x*K, y*K) for x, y in pts], fill=255))
def ell(x0, y0, x1, y1): return mask(lambda d: d.ellipse([x0*K, y0*K, x1*K, y1*K], fill=255))
def grow(m):
    g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
    return g
def put(m, c): cv[m] = c; al[m] = True
def stroke(pts, w, c): put(mask(lambda d: d.line([(x*K, y*K) for x, y in pts], fill=255, width=int(w*K), joint='curve')), c)
def part(m, c, line): put(grow(m), line); put(m, c)
def px(c, *pts):
    for x, y in pts: cv[y, x] = c; al[y, x] = True
def rect(x0, y0, x1, y1, c): cv[y0:y1+1, x0:x1+1] = c; al[y0:y1+1, x0:x1+1] = True


P = [(176, 52, 112), (219, 84, 143), (244, 122, 172), (255, 164, 201), (255, 208, 226)]
TREE = ([(20, 108), (26, 108), (24, 70), (36, 34), (33, 33), (20, 66)], [(22, 74), (8, 46), (10, 45), (25, 68)],
        [(108, 108), (112, 108), (108, 66), (98, 30), (96, 31), (104, 68)], [(108, 70), (120, 44), (122, 45), (110, 76)])
def canopy(c, n, r, bottom, d):
    for _ in range(n*W//128*(bottom+d)//bottom):
        x, y, q = random.uniform(0, W), random.uniform(0, bottom+d), random.uniform(*r)
        put(ell(x-q, y-q, x+q, y+q), c)
def scene(w, h, trees=(0,), d=0, band=1):
    """d: extra height above the ground. band: height of the flat sky stripes."""
    canvas(w, h); random.seed(7)
    for y in range(h): cv[y] = [int(a+(b-a)*(y//band*band)/128) for a, b in ((38, 74), (24, 40), (58, 92))]
    up = d and d-20                      # with extra height, keep the band above the ground clear
    canopy(P[0], 70, (8, 13), 84, up); canopy(P[1], 100 if d else 150, (3, 7), 80, up)
    for dx in trees:
        for a in TREE: part(poly([(x+dx, y+d) for x, y in a]), (122, 74, 66), (74, 38, 48))
    canopy(P[2], 70 if d else 170, (1.5, 4), 78, up); canopy(P[3], 25 if d else 70, (1, 2.2), 74, up)
    for _ in range((60 if d else 190)*w//128):
        x, y = random.randrange(2, w-2), random.randrange(2, 90+up)
        c, e = random.choice(((P[3], P[1]), (P[4], P[2]), (P[3], P[0])))
        px(c, (x-1, y), (x+1, y), (x, y-1), (x, y+1)); px(e, (x, y))
    for _ in range(0 if d else 26):      # resting petals; the banner animates its own
        x, y = random.randrange(8, 120), random.randrange(82, 106); px(P[3], (x, y), (x+1, y)); px(P[2], (x, y+1))
    rect(0, 109+d, w-1, h-1, (150, 98, 62)); rect(0, 118+d, w-1, h-1, (122, 76, 52))
    for _ in range(60*w//128):
        x, y = random.randrange(0, w-3), random.randrange(115, 127)+d
        if y < h: rect(x, y, x+2, y, random.choice(((176, 120, 76), (104, 62, 44))))
    rect(0, 107+d, w-1, 112+d, (126, 196, 72)); rect(0, 107+d, w-1, 108+d, (184, 232, 104))
    for x in range(0, w, 4): rect(x, 113+d, x+2, 113+d+(x*7 % 3), (88, 158, 58))
    rect(0, 106+d, w-1, 106+d, (52, 92, 44))
    return cv

# ---------- palette
SK, SK2, SK3, SKL = (255, 220, 186), (246, 186, 146), (222, 146, 112), (122, 62, 52)
HR, HR2, HR3, HRL = (46, 44, 60), (30, 28, 42), (92, 96, 128), (14, 12, 22)
SW, SW2, SW3, SWL = (50, 50, 60), (34, 34, 43), (78, 78, 92), (12, 12, 18)
YL, YL2 = (255, 214, 48), (226, 160, 22)


def smile(happy):
    m = shape([(54, 61.5, 1), (62, 63), (70, 61.5, 1), (68, 67), (62, 69.5), (56, 67)] if happy else
              [(56, 62.5, 1), (62, 63.6), (68, 62.5, 1), (66, 66), (62, 67.4), (58, 66)])
    part(m, (255, 255, 255), (132, 48, 48)); put(m & (np.arange(H)[:, None] >= 66), (226, 98, 98))
DOWN = ([(75, 71), (80, 75), (84, 85), (84, 89), (79, 90), (75, 83)], (78, 87, 85, 94))      # right arm; mirror() makes the left
ARM = {"down": DOWN,
       "wave0": ([(74, 72), (81, 74), (90, 66), (96, 69), (92, 77), (83, 83), (75, 83)], (91, 60, 99, 69)),
       "wave1": ([(74, 72), (81, 75), (92, 70), (97, 74), (92, 80), (83, 84), (75, 83)], (94, 65, 102, 74)),
       "up": ([(74, 72), (82, 72), (92, 58), (99, 61), (96, 70), (84, 83), (75, 83)], (93, 51, 101, 60)),
       "swing0": ([(75, 72), (82, 75), (91, 77), (92, 83), (85, 85), (75, 83)], (89, 74, 97, 82)),
       "swing1": ([(75, 71), (80, 75), (87, 82), (86, 87), (80, 88), (75, 83)], (83, 84, 90, 91))}
STRIDE = (((-9, -1), (9, -5)), ((-3, 0), (4, -7)), ((9, -5), (-9, -1)), ((4, -7), (-3, 0)))    # foot offsets (left, right)
def mirror(a): pts, (x0, y0, x1, y1) = a; return [(127-x, y) for x, y in pts], (127-x1, y0, 127-x0, y1)
def character(left="down", right="down", face_="smile", stride=None, laptop=None, body=True):
    canvas(128, 128)
    # ---------- body
    hairback = shape([(37, 40), (40, 24), (62, 14), (86, 24), (91, 44), (88, 58), (80, 62), (46, 62), (38, 56)])
    part(hairback, HR2, HRL)
    if body:
        feet = STRIDE[stride] if stride is not None else ((0, 0), (0, 0))
        for x, (fx, fy) in zip((52, 64), feet):              # jeans, shoes
            part(poly([(x, 92), (x+11, 92), (x+11+fx, 104+fy), (x+1+fx, 104+fy)]), (72, 98, 150), (28, 36, 66))
            if stride is None: rect(x+9, 94, x+10, 103, (54, 74, 122)); rect(x+3, 95, x+4, 102, (104, 132, 184))
            x += fx
            part(shape([(x-2, 105.5+fy), (x-1, 102+fy), (x+4, 100+fy), (x+10, 101+fy), (x+11, 105.5+fy)]), (246, 246, 250), (60, 60, 76))
            rect(x-1, 105+fy, x+9, 105+fy, (190, 194, 210)); rect(x+3, 102+fy, x+6, 102+fy, (190, 194, 210))
        for pts, hand in (mirror(ARM[left]), ARM[right]):
            part(ell(*hand), SK, SKL); part(shape(pts), SW, SWL)
        torso = shape([(53, 71), (64, 69), (74, 71), (76, 80), (76, 93), (64, 95), (51, 93), (51, 80)])
        part(torso, SW, SWL)
        put(torso & poly([(72, 70), (84, 70), (84, 98), (74, 98)]), SW2)
        rect(52, 92, 75, 93, SW2); rect(53, 91, 73, 91, SW3)

        # ---------- quarter-zip: tee in the open V, stand collar, short zip, pull
        put(poly([(57, 69), (71, 69), (64, 77)]), (226, 228, 238))
        for q in ([(53, 70), (58, 70), (63.5, 76), (61, 79), (54, 75)], [(75, 70), (70, 70), (64.5, 76), (67, 79), (74, 75)]):
            part(poly(q), SW3, SWL)
        put(poly([(75, 70), (71, 70), (65, 76), (67, 79), (74, 75)]), (64, 64, 77))
        rect(62, 77, 65, 85, SWL)
        for y in range(77, 85): rect(63, y, 64, y, (190, 194, 210) if y % 2 else (112, 116, 134))
        rect(63, 77, 64, 80, (240, 242, 250)); rect(63, 78, 64, 78, (150, 154, 172))

    # ---------- head
    part(ell(82, 49, 90, 60), SK, SKL); rect(85, 53, 86, 56, SK3)      # ear
    face = shape([(40, 44), (62, 28), (85, 44), (85, 56), (78, 67), (63, 73), (48, 68), (40, 57)])
    part(face, SK, SKL)
    put(face & ~shape([(36, 40), (62, 24), (83, 42), (82, 55), (75, 65), (62, 70), (48, 66), (38, 58)]), SK2)
    px((255, 255, 255), (87, 59)); px((176, 186, 206), (88, 59), (87, 60), (88, 60)); px((70, 70, 90), (89, 60), (88, 61))
    EY, BR = (34, 22, 26), (112, 66, 48)
    if face_ in ("smile", "focus"):
        for x in (47, 67):                                   # eyes
            rect(x, 50, x+8, 50, EY); rect(x+1, 49, x+7, 49, EY)
            rect(x+1, 51, x+7, 59, (255, 255, 255)); rect(x+2, 51, x+7, 59, EY); rect(x+3, 60, x+6, 60, EY)
            rect(x+3, 56, x+6, 58, BR); rect(x+4, 58, x+5, 58, (170, 110, 74))
            rect(x+3, 52, x+4, 54, (255, 255, 255)); px((255, 255, 255), (x+6, 57))
        px(EY, (46, 51), (76, 51), (46, 50), (76, 50))
    if face_ == "focus":                                     # lowered lids
        for x in (47, 67): rect(x-1, 49, x+9, 52, SK); rect(x, 53, x+8, 54, EY)
    if face_ == "study":
        for x, end in ((47, 46), (67, 76)):                  # lowered lids, eyes down, the screen reflected in them
            rect(x+1, 53, x+7, 60, (255, 255, 255)); rect(x+2, 54, x+7, 60, EY); rect(x+3, 61, x+6, 61, EY); rect(x+3, 57, x+6, 60, BR)
            rect(x+3, 58, x+4, 60, (206, 234, 255)); px((255, 255, 255), (x+6, 56))
            rect(x, 52, x+8, 53, EY); px(EY, (end, 52), (end, 53))
    if face_ == "blink":
        for x in (47, 67): rect(x, 56, x+8, 57, EY)
    if face_ == "shock":
        for x in (47, 67): part(ell(x, 49, x+9, 61), (255, 255, 255), EY); rect(x+3, 54, x+5, 56, EY)
    if face_ == "panic":
        for x, k in ((48, 1), (74, -1)): stroke([(x, 51), (x+6*k, 55), (x, 59)], 2, EY)
    if face_ == "happy":
        for x in (47, 67): stroke([(x, 58), (x+4.5, 53), (x+9, 58)], 2, EY)
    for x in (43, 76): rect(x, 61, x+4, 62, (255, 172, 150)); px((255, 206, 186), (x+1, 61), (x+3, 61))
    if face_ == "shock": part(ell(59, 62, 66, 69), (150, 40, 50), (104, 34, 40))
    elif face_ == "study": rect(60, 65, 64, 65, (132, 48, 48))
    elif face_ == "focus": rect(57, 64, 65, 64, (132, 48, 48)); px((132, 48, 48), (66, 63), (67, 62))
    elif face_ == "panic":
        part(shape([(55, 62), (62, 61), (69, 62), (69, 68), (62, 70), (55, 68)]), (150, 40, 50), (104, 34, 40))
        rect(57, 62, 67, 63, (255, 255, 255)); rect(58, 67, 66, 68, (226, 98, 98))
    else: smile(happy=face_ == "happy")
    px(SK2, (61, 59), (62, 59))

    # ---------- front hair: choppy fringe
    fringe = shape([(37, 58, 1), (36, 44), (41, 26), (52, 17), (64, 14), (78, 18), (88, 29), (91, 44), (89, 54, 1), (86, 46), (84, 41, 1),
        (81, 49, 1), (78, 44, 1), (76, 47, 1), (69, 38, 1), (66, 47, 1), (63, 43, 1), (59, 49, 1), (56, 44, 1), (53, 48, 1), (50, 43, 1), (45, 51, 1), (44, 46, 1), (41, 53), (40, 57, 1)])
    put(face & np.roll(fringe, 2, 0) & ~fringe, SK2)
    part(fringe, HR, HRL)
    put(fringe & ~shape([(34, 60), (36, 34), (50, 15), (66, 13), (80, 22), (85, 36), (84, 60)]), HR2)
    for a in ([(60, 40), (61, 30), (66, 20)], [(77, 41), (76, 31), (70, 21)], [(52, 41), (52, 31), (58, 20)], [(45, 43), (45, 33), (51, 22)], [(69, 40), (69, 31), (68, 22)]):
        l = mask(lambda d: d.line([(x*K, y*K) for x, y in a], fill=255, width=K, joint="curve")); put(l & fringe, HR2)
    for x0, x1, y in ((42, 45, 32), (47, 52, 29), (54, 60, 27), (63, 68, 27), (71, 75, 29), (78, 81, 32)):
        rect(x0, y, x1, y+1, HR3); rect(x0+1, y+2, x1-1, y+3, (66, 68, 92)); px((150, 156, 190), (x0+1, y), (x0+2, y))
    for t in ([(60, 16), (57, 10), (66, 15)], [(68, 16), (72, 11), (75, 18)]): part(poly(t), HR, HRL); put(poly(t), HR)
    rect(60, 16, 74, 18, HR)
    if laptop is not None:                                   # laptop = (lid height, typing hand 0/1)
        h, tap = laptop
        part(poly([(49, 91-h), (79, 91-h), (79, 91), (49, 91)]), (206, 210, 224), (40, 40, 58)); rect(49, 91-h, 78, 91-h, (240, 242, 250))
        if h > 12: px(P[1], (63, 83), (64, 83), (63, 84), (64, 84)); px(P[2], (62, 82), (65, 82), (62, 85), (65, 85))
        part(poly([(46, 91), (82, 91), (81, 94), (47, 94)]), (160, 164, 184), (40, 40, 58))
        part(ell(44, 87-tap, 51, 94-tap), SK, SKL); part(ell(77, 86+tap, 84, 93+tap), SK, SKL)
    return cv.copy(), al.copy()

def blit(bg, spr, dx=0, dy=0):
    c, a = spr; ys, xs = np.nonzero(a); Y, X = ys+int(dy), xs+int(dx)
    k = (Y >= 0) & (Y < bg.shape[0]) & (X >= 0) & (X < bg.shape[1]); bg[Y[k], X[k]] = c[ys[k], xs[k]]
def flip(spr): return spr[0][:, ::-1], spr[1][:, ::-1]
def spin(spr, scale, deg):
    im = Image.fromarray(np.dstack([spr[0], spr[1]*np.uint8(255)])).rotate(deg, Image.NEAREST, expand=True)
    a = np.asarray(im.resize([max(1, int(v*scale)) for v in im.size], Image.NEAREST)); return a[..., :3], a[..., 3] > 0
def big(a, k): return Image.fromarray(a).resize((a.shape[1]*k, a.shape[0]*k), Image.NEAREST)

# ---------- avatar: hunched over a laptop on plain white
def avatar(n=96):
    head, solid = character(face_="study", body=False)
    skin = np.isin(head @ np.array((65536, 256, 1)), [c[0]*65536+c[1]*256+c[2] for c in (SK, SK2)])
    for y, k in ((64, .1), (69, .12)):          # screen light on the lower face
        m = skin & (np.arange(128)[:, None] >= y); head[m] = head[m]*(1-k)+np.array((226, 240, 255))*k
    canvas(n, n); cv[:] = 255; c = n/2
    for m in (1, -1):                            # shoulders and forearms, hands behind the screen
        part(shape([(c+m*x, y) for x, y in ((2, 62), (14, 62), (21, 67), (27, 79), (26, 87), (12, 88), (2, 88))]), SW if m < 0 else SW2, SWL)
        stroke([(c+m*17, 74), (c+m*20, 82)], 1, SWL)
    blit(cv, (head, solid), c-64, 0)
    rect(24, 91, 71, 91, (206, 208, 220)); rect(28, 92, 67, 92, (228, 230, 238))
    part(poly([(c-19, 72), (c+19, 72), (c+20, 90), (c-20, 90)]), (206, 210, 224), (40, 40, 58))
    rect(29, 72, 66, 72, (244, 248, 255)); rect(28, 88, 67, 89, (160, 164, 184))
    px(P[1], (47, 79), (48, 79), (47, 82), (48, 82), (46, 80), (46, 81), (49, 80), (49, 81)); px((255, 240, 246), (47, 80), (48, 80), (47, 81), (48, 81))
    return big(np.roll(cv, -3, 0), 11)           # sits a little higher so the circle crop clears the laptop

# ---------- pig (faces right)
def pig(step=0, scared=False):
    canvas(62, 50); pk, sh, line, dk = (255, 184, 190), (240, 144, 162), (116, 40, 68), (50, 20, 34)
    for i, x in enumerate((13, 22, 34, 42)):
        up = (i+step) % 2; x += 2-4*up
        part(poly([(x, 36), (x+6, 36), (x+6, 46-2*up), (x, 46-2*up)]), sh, line); rect(x, 44-2*up, x+5, 45-2*up, dk)
    stroke([(8, 24), (4, 21), (2, 24), (5, 26)], 1.6, line)
    for e in ([(27, 13), (31, 3), (37, 11)], [(39, 12), (46, 4), (48, 16)]): part(poly(e), sh, line)
    body = ell(6, 9, 51, 42); part(body, pk, line); put(body & ~ell(3, 3, 51, 36), sh); put(ell(14, 13, 24, 18), (255, 216, 216))
    if scared:
        for x in (33, 42): part(ell(x, 17, x+7, 26), (255, 255, 255), dk); rect(x+3, 21, x+4, 22, dk)
        part(ell(39, 34, 47, 41), (150, 40, 50), dk)
    else:
        rect(35, 21, 37, 26, dk); rect(43, 21, 45, 26, dk); px((255, 255, 255), (36, 21), (44, 21))
        stroke([(32, 16), (39, 20)], 2, dk); stroke([(48, 16), (42, 20)], 2, dk); rect(40, 37, 46, 37, dk)
    part(ell(44, 25, 58, 36), (255, 158, 174), line); rect(48, 29, 49, 32, line); rect(53, 29, 54, 32, line)
    return cv.copy(), al.copy()

# ---------- banner
BW, BH, D = 426, 150, 32                 # D lifts the scene so the ground sits at y=138
HOME, PORTAL = 320, (236, 102)           # where the hero stands; portal centre
NOTICE, RUN, REENTER, STOP, OPEN, DRAG, SUCK, SHUT, CHEER, FRAMES = 22, 33, 49, 86, 111, 115, 123, 136, 140, 170
def text(t, cx, y, size, c, line):
    f = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Rounded Bold.ttf", size*K)
    m = mask(lambda d: d.text((cx*K, y*K), t, fill=255, font=f, anchor="mm"))
    if line: put(grow(grow(m)), line)
    put(m, c)
def sign():
    canvas(BW, BH); wood, dark, line = (196, 138, 86), (166, 110, 66), (74, 38, 48)
    for x in (84, 218): part(poly([(x, 50), (x+7, 50), (x+7, 139), (x, 139)]), dark, line); rect(x+1, 50, x+2, 137, wood)
    part(poly([(60, 10), (247, 10), (247, 64), (60, 64)]), wood, line)
    rect(60, 10, 246, 11, (226, 174, 118)); rect(60, 61, 246, 63, dark)
    for y in (28, 46): rect(60, y, 246, y, dark)
    r = random.Random(3)
    for _ in range(60):  # wood grain, kept off the lettering
        x, y = r.randrange(62, 234), r.randrange(14, 60)
        if not (y > 18 and 68 < x < 230): rect(x, y, x+r.randrange(4, 11), y, dark)
    for x in (64, 241):
        for y in (15, 57): rect(x, y, x+1, y+1, line)
    text("Raymond Tran", 153.5, 29, 22, (255, 240, 214), line); text("Software engineer", 153.5, 50, 13, line, None)
    return cv.copy(), al.copy()

def box(a, x0, y0, x1, y1, c): a[max(0, int(y0)):max(0, int(y1)+1), max(0, int(x0)):max(0, int(x1)+1)] = c
def dot(a, x, y, r, c):
    yy, xx = np.ogrid[:a.shape[0], :a.shape[1]]; a[(xx-x)**2+(yy-y)**2 <= r*r] = c
def star(a, x, y, n, c): box(a, x-n, y, x+n, y, c); box(a, x, y-n, x, y+n, c)
GLYPH = {"o": "0110 1001 1001 1001 0110", "p": "1110 1001 1001 1110 1000", "e": "0110 1001 1111 1000 0111", "n": "1110 1001 1001 1001 1001",
         "_": "0000 0000 0000 0000 1111", "r": "101 110 100 100 100", "t": "010 111 010 010 011", "a": "0110 0001 0111 1001 0111", "l": "10 10 10 10 01",
         "(": "01 10 10 10 01", ")": "10 01 01 01 10"}
def editor(a, t):                        # the code window; t = frames since it opened
    x, y, code = 359, 68, "open_portal()"
    box(a, x-1, y-1, x+65, y+37, (20, 16, 34)); box(a, x, y, x+64, y+36, (34, 30, 54)); box(a, x, y, x+64, y+5, (84, 74, 122))
    for i, c in enumerate(((255, 110, 110), (255, 214, 48), (120, 220, 120))): box(a, x+2+4*i, y+2, x+3+4*i, y+3, c)
    for i, (dx, w, c) in enumerate(((3, 22, P[2]), (7, 34, (110, 200, 255)), (7, 26, (255, 214, 48)))):
        if t > i: box(a, x+dx, y+10+5*i, x+dx+min(w, 14*(t-i)), y+11+5*i, c)
    gx = x+3
    for ch in code[:max(0, t-4)]:
        rows = GLYPH[ch].split()
        for j, row in enumerate(rows):
            for i, b in enumerate(row):
                if b == "1": a[y+27+j, gx+i] = (170, 250, 170)
        gx += len(rows[0])+1
    if t % 4 < 2: box(a, gx, y+27, gx+1, y+31, (255, 255, 255))
def portal(a, s, t):
    if s <= 0: return
    cx, cy = PORTAL; yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]; u, v = (xx-cx)/(23*s), (yy-cy)/(33*s)
    r = np.hypot(u, v); w = (np.arctan2(v, u)/(2*math.pi)*2 + r*1.5 + t*0.13) % 1
    a[r < 1.08] = (24, 28, 96)
    for lo, c in ((0, (36, 56, 170)), (.25, (60, 120, 240)), (.5, (110, 200, 255)), (.75, (214, 246, 255))): a[(r < 1) & (w >= lo)] = c
    a[(r < 1) & (r > .9)] = (214, 246, 255); a[r < .24] = (24, 28, 96)
def bubble(a, cx):
    box(a, cx-8, 18, cx+8, 37, (40, 26, 46)); box(a, cx-7, 19, cx+7, 36, (255, 255, 255)); box(a, cx-2, 37, cx+2, 38, (255, 255, 255)); box(a, cx-1, 39, cx+1, 40, (40, 26, 46))
    box(a, cx-1, 22, cx+1, 29, (226, 50, 70)); box(a, cx-1, 32, cx+1, 34, (226, 50, 70))

def hero_x(f):
    if f < RUN: return HOME
    if f < REENTER: return HOME+10*(f-RUN)
    return min(HOME, -48+10*(f-REENTER))
def pig_x(f):                            # None while off stage
    if 10 <= f < NOTICE: return -32+7*(f-10)
    if NOTICE <= f < 62: return 52+11*(f-NOTICE)
    if 75 <= f < STOP: return -32+9*(f-75)
    if STOP <= f < DRAG: return 67+3.6*(f-STOP)
    if DRAG <= f < SUCK: return 171+1.5*(f-DRAG)+2*(f % 2)
def banner():
    bg = scene(BW, BH, (0, 110, 200, 306), D, 6).copy(); board = sign(); r = random.Random(5); cache = {}
    def hero(**k):
        key = tuple(sorted(k.items()))
        if key not in cache: cache[key] = character(**k)
        return cache[key]
    pigs = {(i, s): pig(i, s) for i in (0, 1) for s in (False, True)}
    petals = [(r.uniform(6, BW-6), r.uniform(0, 138), r.uniform(3, 7), r.uniform(0, 6.3)) for _ in range(34)]
    bits = [(r.uniform(-7, 7), r.uniform(-7.5, -2.5), r.choice(((255, 214, 48), (110, 200, 255), P[2], (255, 255, 255), (120, 220, 120)))) for _ in range(44)]
    for f in range(FRAMES):
        a = bg.copy(); x = hero_x(f); running = NOTICE+5 <= f < STOP
        for x0, y0, sway, ph in petals:
            y = (y0+138*f/FRAMES) % 138; u = int(x0+sway*math.sin(y/138*4*math.pi+ph)+y*0.12)
            if y < 136 and 0 < u < BW-2: box(a, u, y, u+1, y+1, P[4]); a[int(y)+1, u+f//4 % 2] = P[2]
        blit(a, board)
        # portal, then whatever it is swallowing
        if OPEN <= f < CHEER: portal(a, min(1, (f-OPEN+1)/4, (CHEER-f)/4)*(1+.04*(f % 2)), f)
        if DRAG <= f < SHUT:
            for i in range(7):
                q = (f*0.14+i*0.37) % 1; ang = math.pi+(i-3)*0.17; d = 104-74*q
                for j in range(int(5+9*q)): u, v = PORTAL[0]+math.cos(ang)*(d+j), PORTAL[1]+math.sin(ang)*(d+j)*.7; box(a, u, v, u, v+(j < 4), (214, 246, 255))
        p = pig_x(f)
        if p is not None:
            sp = pigs[f % 2, f >= DRAG]
            if f >= DRAG: sp = flip(sp)   # tries to run away
            blit(a, sp, p-31, 92-(f % 2))
        elif SUCK <= f < SHUT:
            t = (f-SUCK+1)/(SHUT-SUCK); c, m = spin(flip(pigs[f % 2, True]), 1-.9*t, -600*t*t)
            cx = 183+(PORTAL[0]-183)*t; cy = 116+(PORTAL[1]-116)*t-26*math.sin(math.pi*t)
            blit(a, (c, m), cx-m.shape[1]/2, cy-m.shape[0]/2)
        # hero
        if running:
            for j in range(1, 5):         # dust
                if f-j >= NOTICE+5: dot(a, (hero_x(f-j) if f-j >= RUN else x-j*7)-12, 135-j*1.5, 4.5-j*.8, (236, 214, 222) if j % 2 else (206, 178, 198))
            bob = (2, 0)[f % 2]; blit(a, flip(hero(left=("swing0", "swing1")[f//2 % 2], right=("swing1", "swing0")[f//2 % 2], face_="panic", stride=f % 4)), x-64, D-bob)
            for j in range(3): u, v = x-34-5*((f+j) % 3)-4*j, 60+9*j-3*((f+j) % 3); box(a, u, v, u+2, v+1, (110, 200, 255)); box(a, u+1, v-1, u+1, v-1, (214, 246, 255))
        elif f < NOTICE: blit(a, hero(right="wave%d" % (f//4 % 2), face_="blink" if f in (12, 13) else "smile"), x-64, D)
        elif f < RUN: blit(a, hero(face_="shock"), x-64, D-(4 if f == NOTICE else 2 if f == NOTICE+1 else 0)); bubble(a, x)
        elif f < CHEER:
            t = f-STOP; lid = min(15, 3+4*t); typing = 4 <= t < OPEN-STOP
            blit(a, hero(face_="focus" if f < OPEN+2 else "shock" if f < DRAG+3 else "smile", laptop=(lid, f % 2 if typing else 0)), x-64, D)
            if 3 <= t and f < DRAG: editor(a, t-3)
        else:
            t = f-CHEER
            for vx, vy, c in bits:
                u, v = x+math.copysign(24, vx)+vx*t*.8, 84+vy*t+.36*t*t
                if t < 26 and v < 135 and 0 < u < BW-4: box(a, u, v, u+2, v+1+(f+int(vx*3)) % 2, c)
            if t < 24: blit(a, hero(left="up", right="up", face_="happy"), x-64, D-int(11*abs(math.sin(t*math.pi/8))))
            else: blit(a, hero(right="wave%d" % (f//4 % 2)), x-64, D)
        if SHUT+2 <= f < SHUT+9:
            t = f-SHUT-1
            for i in range(8): star(a, PORTAL[0]+math.cos(i*math.pi/4)*t*7, PORTAL[1]+math.sin(i*math.pi/4)*t*7, max(0, 3-t//2), (214, 246, 255) if i % 2 else (255, 214, 48))
        yield a

if __name__ == "__main__":
    avatar().save("avatar.png", optimize=True)
    fr = list(banner()); big(fr[0], 3).save("../banner.png", optimize=True)
    cols = np.unique(np.concatenate([np.unique(a.reshape(-1, 3), axis=0) for a in fr]), axis=0); assert len(cols) < 256, len(cols)
    pal = Image.new("P", (1, 1)); pal.putpalette(np.vstack([cols, np.zeros((256-len(cols), 3), np.uint8)]).tobytes())
    key = {tuple(c): i for i, c in enumerate(cols)}
    def index(a):                        # exact colours, no dithering
        code = a.astype(np.int32) @ (65536, 256, 1); u, inv = np.unique(code, return_inverse=True)
        im = Image.fromarray(np.array([key[c >> 16, c >> 8 & 255, c & 255] for c in u], np.uint8)[inv].reshape(code.shape), "P"); im.putpalette(pal.getpalette())
        return im.resize((BW*3, BH*3), Image.NEAREST)
    g = [index(a) for a in fr]
    g[0].save("../banner.gif", save_all=True, append_images=g[1:], duration=90, loop=0, optimize=True, disposal=1)
