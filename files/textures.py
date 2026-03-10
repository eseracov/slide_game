"""
textures.py  —  Pre-baked surface cache + 6 randomisable themes.

Performance notes:
- No per-pixel Python loops (was the biggest lag source in make_noise_surface).
- Tile textures use fill() + pygame.draw only.
- All heavy surfaces built once at level load, never in the game loop.
"""
import pygame, math, random

# ─────────────────────────────────────────────────────────────────────────────
THEMES = [
    {"name":"Deep Space",  "bg":(8,8,14),    "floor":(18,16,28), "wall":(32,28,46),
     "grid":(24,22,36),    "star":(160,160,255),
     "orbs":[(100,50,220),(220,60,130),(50,160,240),(200,100,50)],
     "accent":(160,110,255),"coin_o":(255,200,50),"coin_i":(255,245,120)},

    {"name":"Lava Core",   "bg":(14,6,4),    "floor":(30,14,10), "wall":(50,22,14),
     "grid":(38,18,12),    "star":(255,140,80),
     "orbs":[(220,60,20),(255,120,0),(180,30,10),(255,80,40)],
     "accent":(255,100,40),"coin_o":(255,215,0),"coin_i":(255,255,120)},

    {"name":"Neon Cyber",  "bg":(4,10,16),   "floor":(8,20,30),  "wall":(14,34,50),
     "grid":(12,28,42),    "star":(0,255,200),
     "orbs":[(0,200,200),(0,100,255),(0,255,150),(50,50,255)],
     "accent":(0,220,200), "coin_o":(0,255,200),"coin_i":(200,255,245)},

    {"name":"Toxic Swamp", "bg":(6,12,6),    "floor":(14,24,12), "wall":(24,40,20),
     "grid":(18,30,16),    "star":(120,255,80),
     "orbs":[(60,200,40),(120,255,0),(40,160,20),(180,255,60)],
     "accent":(100,255,60),"coin_o":(180,255,50),"coin_i":(230,255,180)},

    {"name":"Void Ice",    "bg":(6,10,18),   "floor":(14,22,38), "wall":(24,36,58),
     "grid":(18,28,46),    "star":(180,220,255),
     "orbs":[(80,160,255),(120,200,255),(60,120,220),(160,220,255)],
     "accent":(120,200,255),"coin_o":(180,220,255),"coin_i":(240,250,255)},

    {"name":"Gold Temple", "bg":(14,10,4),   "floor":(28,20,10), "wall":(46,34,16),
     "grid":(36,26,12),    "star":(255,200,80),
     "orbs":[(200,160,0),(255,200,50),(180,120,0),(255,160,20)],
     "accent":(255,190,50),"coin_o":(255,215,0),"coin_i":(255,250,160)},
]


# ─────────────────────────────────────────────────────────────────────────────
#  Fast surface builders  (no Python pixel loops)
# ─────────────────────────────────────────────────────────────────────────────
def make_floor_tile(size, color):
    s = pygame.Surface((size, size))
    s.fill(color)
    r,g,b = color
    # Scatter a few small rect "pores"
    rng = random.Random(r*3+g*7+b)
    for _ in range(10):
        px=rng.randint(3,size-5); py=rng.randint(3,size-5)
        dr=rng.randint(-12,12)
        dc=(max(0,r+dr),max(0,g+dr),max(0,b+dr))
        pygame.draw.rect(s,dc,(px,py,rng.randint(2,4),rng.randint(2,4)))
    # Bevel lines
    hi=(min(255,r+24),min(255,g+24),min(255,b+24))
    dk=(max(0,r-20),max(0,g-20),max(0,b-20))
    pygame.draw.line(s,hi,(1,1),(size-2,1))
    pygame.draw.line(s,hi,(1,1),(1,size-2))
    pygame.draw.line(s,dk,(1,size-2),(size-2,size-2))
    pygame.draw.line(s,dk,(size-2,1),(size-2,size-2))
    return s


def make_wall_tile(size, color):
    s = pygame.Surface((size, size))
    s.fill(color)
    r,g,b = color
    mid=size//2
    dk=(max(0,r-18),max(0,g-18),max(0,b-18))
    pygame.draw.line(s,dk,(3,mid),(size-3,mid),1)
    pygame.draw.line(s,dk,(size//4,3),(size//4,mid-1),1)
    pygame.draw.line(s,dk,(3*size//4,mid+1),(3*size//4,size-3),1)
    hi=(min(255,r+32),min(255,g+32),min(255,b+32))
    pygame.draw.line(s,hi,(0,0),(size-1,0),2)
    pygame.draw.line(s,hi,(0,0),(0,size-1),2)
    return s


def make_painted_tile(size, color):
    s = pygame.Surface((size, size))
    s.fill(color)
    r,g,b = color
    # Gloss strip (SRCALPHA blit onto normal surface)
    gloss = pygame.Surface((size, size//3), pygame.SRCALPHA)
    gloss.fill((255,255,255,22))
    s.blit(gloss,(0,4))
    hi=(min(255,r+55),min(255,g+55),min(255,b+55))
    pygame.draw.rect(s,hi,(2,2,size-4,size-4),2)
    return s


def make_glow_circle(radius, color, alpha_center=180):
    d = radius*2
    s = pygame.Surface((d,d), pygame.SRCALPHA)
    r,g,b = color[0],color[1],color[2]
    # Draw concentric circles — fast because it's pygame C calls
    for rr in range(radius,0,-2):
        t = rr/radius
        a = int(alpha_center*(1-t*t))
        pygame.draw.circle(s,(r,g,b,max(0,min(255,a))),(radius,radius),rr)
    return s


def make_vignette(w, h):
    s = pygame.Surface((w,h), pygame.SRCALPHA)
    # 4 corner gradient rects — much faster than per-pixel
    steps = 18
    for i in range(steps):
        t = i/steps
        m = int(t * min(w,h)*0.52)
        a = int(150*t*t)
        rect = pygame.Rect(m,m,w-2*m,h-2*m)
        if rect.w>0 and rect.h>0:
            pygame.draw.rect(s,(0,0,0,a),rect)
    return s


def make_scanlines(w, h):
    # Blit a tiny tile repeatedly — faster than drawing every line
    tile = pygame.Surface((w,2), pygame.SRCALPHA)
    tile.fill((0,0,0,0))
    pygame.draw.line(tile,(0,0,0,10),(0,0),(w,0))
    s = pygame.Surface((w,h), pygame.SRCALPHA)
    for y in range(0,h,2):
        s.blit(tile,(0,y))
    return s


def make_background(w, h, theme):
    s = pygame.Surface((w,h))
    s.fill(theme["bg"])
    sc = theme["star"]
    rng = random.Random(42)
    for _ in range(200):
        x=rng.randint(0,w-1); y=rng.randint(0,h-1)
        br=rng.randint(50,190); r2=rng.randint(1,2)
        col=(sc[0]*br//255, sc[1]*br//255, min(255,sc[2]*br//255))
        pygame.draw.circle(s,col,(x,y),r2)
    for _ in range(4):
        nx=rng.randint(0,w); ny=rng.randint(0,h)
        nr=rng.randint(90,220)
        col=rng.choice(theme["orbs"])
        blob=make_glow_circle(nr,col,18)
        s.blit(blob,(nx-nr,ny-nr))
    return s


def make_hud_panel(w, h):
    s = pygame.Surface((w,h), pygame.SRCALPHA)
    s.fill((8,6,18,215))
    pygame.draw.rect(s,(58,46,98,140),(0,0,w,h),1,border_radius=14)
    return s


def make_progress_bg(w, h):
    s = pygame.Surface((w,h), pygame.SRCALPHA)
    s.fill((20,16,36,215))
    pygame.draw.rect(s,(52,42,88,160),(0,0,w,h),1,border_radius=h//2)
    return s


def make_win_overlay(w, h):
    pw,ph=520,470
    px=w//2-pw//2; py=h//2-ph//2
    s=pygame.Surface((w,h),pygame.SRCALPHA)
    s.fill((0,0,0,172))
    pygame.draw.rect(s,(14,10,26,250),(px,py,pw,ph),border_radius=24)
    return s


def make_particle_dot(size, color):
    sz=max(2,size)
    s=pygame.Surface((sz*2,sz*2),pygame.SRCALPHA)
    r,g,b=color[0],color[1],color[2]
    for rr in range(sz,0,-1):
        a=int(255*(rr/sz)**0.65)
        pygame.draw.circle(s,(r,g,b,a),(sz,sz),rr)
    return s


# ─────────────────────────────────────────────────────────────────────────────
class TextureCache:
    def __init__(self, sw, sh, tile_size, skin_color):
        self.sw=sw; self.sh=sh; self.tile_size=tile_size
        self._pcache={}
        self._theme_idx=0
        self.theme=THEMES[0]
        self._build(skin_color)

    def new_theme(self, skin_color):
        # BUG FIX: was building list of indices then choosing index,
        # now correctly chooses a theme DICT.
        others=[t for t in THEMES if t is not self.theme]
        self.theme = random.choice(others if others else THEMES)
        self._pcache.clear()
        self._build(skin_color)

    def refresh_paint(self, color):
        self.paint_color  = color
        self.painted_tile = make_painted_tile(self.tile_size, color)
        self.player_glow  = make_glow_circle(58, color, 90)

    def get_dot(self, color, size):
        k=(color[0]>>3,color[1]>>3,color[2]>>3,size)
        if k not in self._pcache:
            self._pcache[k]=make_particle_dot(size,color)
        return self._pcache[k]

    def _build(self, skin_color):
        t=self.theme; ts=self.tile_size; w=self.sw; h=self.sh
        self.paint_color  = skin_color
        self.floor_tile   = make_floor_tile(ts, t["floor"])
        self.wall_tile    = make_wall_tile(ts,  t["wall"])
        self.painted_tile = make_painted_tile(ts, skin_color)
        self.coin_glow    = make_glow_circle(36, t["coin_o"], 120)
        self.player_glow  = make_glow_circle(56, skin_color,  88)
        self.vignette     = make_vignette(w,h)
        self.scanlines    = make_scanlines(w,h)
        self.hud_panel    = make_hud_panel(w-40,64)
        self.prog_bg      = make_progress_bg(w-120,22)
        self.background   = make_background(w,h,t)
        self.win_overlay  = make_win_overlay(w,h)
        # flash surface reused each frame
        self.flash        = pygame.Surface((ts,ts))
        self.flash.fill((255,255,255))
        self.shadow       = pygame.Surface((ts,8),pygame.SRCALPHA)
        self.shadow.fill((0,0,0,50))
        self.trail_a      = [int((i+1)*32) for i in range(8)]
        # expose theme values used in game loop
        self.grid_col   = t["grid"]
        self.coin_o     = t["coin_o"]
        self.coin_i     = t["coin_i"]
        self.accent     = t["accent"]
        self.theme_name = t["name"]
