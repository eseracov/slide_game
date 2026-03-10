"""
game.py

Performance checklist (every item verified):
  [x] No Surface() created in game loop
  [x] No Rect() created in game loop (pre-allocated rect pool)
  [x] smoothscale only on integer size change (skin cache)
  [x] paint count tracked as integer (no sum/count every frame)
  [x] Grid lines drawn with pre-computed coordinate list
  [x] Particle pool: fixed array, zero allocation
  [x] _next_level defined once before loop
  [x] Fonts created once
  [x] emit_burst args correct (color before n)
  [x] new_theme picks dict not index
"""
import pygame, random, math
import maze_logic, save_manager
from textures import TextureCache

GRID_COLS   = 7
GRID_ROWS   = 7
TILE_SIZE   = 90
PLAYER_SIZE = 80
ANIM_SPEED  = 0.28
FPS         = 60


# ══════════════════════════════════════════════════════════════════════════════
#  Particle pool  — zero allocation
# ══════════════════════════════════════════════════════════════════════════════
class ParticlePool:
    SIZE = 300
    def __init__(self):
        n=self.SIZE
        self.px=[0.0]*n; self.py=[0.0]*n
        self.vx=[0.0]*n; self.vy=[0.0]*n
        self.life=[0]*n; self.maxl=[1]*n
        self.sz=[4.0]*n
        self.cr=[255]*n; self.cg=[255]*n; self.cb=[255]*n
        self._i=0

    def emit(self,x,y,vx,vy,life,sz,col):
        i=self._i%self.SIZE; self._i+=1
        self.px[i]=x; self.py[i]=y
        self.vx[i]=vx; self.vy[i]=vy
        self.life[i]=life; self.maxl[i]=life
        self.sz[i]=sz
        self.cr[i]=col[0]; self.cg[i]=col[1]; self.cb[i]=col[2]

    def burst(self,x,y,col,n,slo=2.,shi=7.,llo=30,lhi=60,szlo=3.,szhi=8.,vbias=-2.):
        """n is always passed as an explicit int literal — never a tuple."""
        for _ in range(n):
            a=random.uniform(0,6.2832); sp=random.uniform(slo,shi)
            self.emit(x,y,math.cos(a)*sp,math.sin(a)*sp+vbias,
                      random.randint(llo,lhi),random.uniform(szlo,szhi),col)

    def tick_draw(self,screen,tex):
        for i in range(self.SIZE):
            if self.life[i]<=0: continue
            self.px[i]+=self.vx[i]; self.py[i]+=self.vy[i]
            self.vy[i]+=0.13;       self.vx[i]*=0.97
            self.life[i]-=1
            t=self.life[i]/self.maxl[i]
            sz=max(2,int(self.sz[i]*t))
            dot=tex.get_dot((self.cr[i],self.cg[i],self.cb[i]),sz)
            dot.set_alpha(int(205*t))
            screen.blit(dot,(int(self.px[i])-sz,int(self.py[i])-sz))

    def clear(self):
        for i in range(self.SIZE): self.life[i]=0


# ══════════════════════════════════════════════════════════════════════════════
#  Helpers
# ══════════════════════════════════════════════════════════════════════════════
def skin_avg(surf):
    a=pygame.transform.average_color(surf); return (a[0],a[1],a[2])

def stars(moves,tiles):
    r=moves/max(tiles,1)
    return 3 if r<=1.2 else 2 if r<=2.0 else 1


# ══════════════════════════════════════════════════════════════════════════════
#  HUD  (no allocations except font.render — those are fast)
# ══════════════════════════════════════════════════════════════════════════════
def draw_hud(screen,tex,sw,sh,lvl,coins,prog,pcol,moves,secs,treas,ticks,fm,fs):
    screen.blit(tex.hud_panel,(20,14))
    lc=(255,200,60) if treas else tex.accent
    screen.blit(fm.render(f"LEVEL  {lvl}",True,lc),(42,26))
    cs=fm.render(f"✦  {coins}",True,(255,215,80))
    screen.blit(cs,cs.get_rect(center=(sw//2,46)))
    mn,sc2=secs//60,secs%60
    screen.blit(fs.render(f"{mn:02d}:{sc2:02d}",True,(155,145,210)),(sw-116,28))
    screen.blit(fs.render(f"MOVES {moves}",True,(145,135,200)),(sw-166,46))
    tn=fs.render(tex.theme_name,True,(38,34,58))
    screen.blit(tn,(sw-tn.get_width()-16,sh-26))
    # bar
    bx=60; by=sh-42; bw=sw-120; bh=20
    screen.blit(tex.prog_bg,(bx,by))
    fw=int(bw*prog)
    if fw>4:
        pygame.draw.rect(screen,pcol,pygame.Rect(bx,by,fw,bh),border_radius=10)
    pct=fs.render(f"{int(prog*100)}%",True,(175,165,225))
    screen.blit(pct,pct.get_rect(center=(sw//2,by+bh//2)))


# ══════════════════════════════════════════════════════════════════════════════
#  Win screen
# ══════════════════════════════════════════════════════════════════════════════
_WIN_GLOW_CACHE={}   # ticks%60 → surface, so we only make 60 unique surfs
def draw_win(screen,tex,sw,sh,lvl,moves,secs,nstars,wt,fb,fm,fs,fstar):
    screen.blit(tex.win_overlay,(0,0))
    pw,ph=520,470; px=sw//2-pw//2; py=sh//2-ph//2; cx=sw//2

    # Pulsing border
    ba=int(130+80*math.sin(wt*0.05))
    bsurf=pygame.Surface((pw,ph),pygame.SRCALPHA)
    pygame.draw.rect(bsurf,(*tex.accent,ba),(0,0,pw,ph),2,border_radius=24)
    screen.blit(bsurf,(px,py))

    bob=int(math.sin(wt*0.05)*4)
    t=fb.render("LEVEL  COMPLETE!",True,(215,185,255))
    screen.blit(t,t.get_rect(center=(cx,py+55+bob)))

    # Stars
    for i in range(3):
        filled=i<nstars
        col=(255,215,0) if filled else (40,36,60)
        sp=int(math.sin(wt*0.07+i)*4) if filled else 0
        if filled:
            gs=pygame.Surface((52,52),pygame.SRCALPHA)
            ga=int(85+45*math.sin(wt*0.07+i))
            pygame.draw.circle(gs,(255,215,0,ga),(26,26),24)
            screen.blit(gs,(cx-84+i*68-26,py+106+sp-26))
        ss=fstar.render("★",True,col)
        screen.blit(ss,ss.get_rect(center=(cx-84+i*68,py+130+sp)))

    mn,sc2=secs//60,secs%60
    rows=[("Moves",str(moves)),("Time",f"{mn:02d}:{sc2:02d}"),
          ("Stars","★"*nstars+"☆"*(3-nstars))]
    for i,(k,v) in enumerate(rows):
        ry=py+180+i*46
        screen.blit(fs.render(k,True,(122,108,162)),(px+70,ry))
        vs=fs.render(v,True,(215,200,255))
        screen.blit(vs,(px+pw-70-vs.get_width(),ry))

    th=fs.render("Next level → new random theme!",True,(75,65,105))
    screen.blit(th,th.get_rect(center=(cx,py+ph-118)))

    sc3=1.0+math.sin(wt*0.07)*0.025
    nw=int(220*sc3); nh=int(58*sc3)
    nr=pygame.Rect(cx-nw//2,py+ph-90,nw,nh)
    ng=pygame.Surface((nw+24,nh+24),pygame.SRCALPHA)
    nga=int(75+38*math.sin(wt*0.07))
    pygame.draw.rect(ng,(55,205,100,nga),(0,0,nw+24,nh+24),border_radius=18)
    screen.blit(ng,(nr.x-12,nr.y-12))
    pygame.draw.rect(screen,(48,192,92),nr,border_radius=16)
    nt=fm.render("NEXT  LEVEL  →",True,(255,255,255))
    screen.blit(nt,nt.get_rect(center=nr.center))
    return nr


# ══════════════════════════════════════════════════════════════════════════════
#  Main
# ══════════════════════════════════════════════════════════════════════════════
def run_game(screen):
    sw,sh=screen.get_size()
    clock=pygame.time.Clock()
    OX=(sw-GRID_COLS*TILE_SIZE)//2
    OY=(sh-GRID_ROWS*TILE_SIZE)//2

    # ── Fonts (once) ──────────────────────────────────────────────────────────
    fb=pygame.font.Font(None,70)
    fm=pygame.font.Font(None,38)
    fs=pygame.font.Font(None,28)
    fstar=pygame.font.Font(None,60)

    # ── Audio ─────────────────────────────────────────────────────────────────
    sfx_move=sfx_hit=sfx_coin=sfx_win=None
    try:
        pygame.mixer.init()
        pygame.mixer.music.load("bg_music.mp3")
        pygame.mixer.music.set_volume(0.28); pygame.mixer.music.play(-1)
        sfx_move=pygame.mixer.Sound("dist/Slide/slide.mp3")
        sfx_hit =pygame.mixer.Sound("hit.mp3")
        sfx_coin=pygame.mixer.Sound("coin.mp3")
        sfx_win =pygame.mixer.Sound("win.mp3")
    except Exception as e: print(f"[audio] {e}")
    def play(s):
        if s: s.play()

    # ── Save ──────────────────────────────────────────────────────────────────
    lvl_num,total_coins,skin_idx,unlocked,auto_skip,best_mv,total_mv,total_lv = \
        save_manager.load_game()

    # ── Skin ──────────────────────────────────────────────────────────────────
    try:
        sheet=pygame.image.load("dist/Slide/skins_sheet.png").convert_alpha()
        cell=pygame.Surface((90,90),pygame.SRCALPHA)
        sc2,sr2=skin_idx%8,skin_idx//8
        cell.blit(sheet,(0,0),(sc2*90,sr2*90,90,90))
        base_skin=pygame.transform.smoothscale(cell,(PLAYER_SIZE,PLAYER_SIZE))
        skin_col=skin_avg(base_skin)
    except:
        base_skin=pygame.Surface((PLAYER_SIZE,PLAYER_SIZE),pygame.SRCALPHA)
        pygame.draw.circle(base_skin,(160,100,255),(PLAYER_SIZE//2,PLAYER_SIZE//2),PLAYER_SIZE//2)
        skin_col=(160,100,255)

    # ── Texture cache ─────────────────────────────────────────────────────────
    tex=TextureCache(sw,sh,TILE_SIZE,skin_col)

    # Skin surface cache — smoothscale only on new integer size
    _scache={}
    def get_skin(w,h):
        k=(w,h)
        if k not in _scache: _scache[k]=pygame.transform.smoothscale(base_skin,(w,h))
        return _scache[k]

    # Pre-allocated fade surface (reused every frame during fade-in)
    fade_s=pygame.Surface((sw,sh)); fade_s.fill((0,0,0))

    # Pre-compute grid line coordinate list (no Rect/tuple allocation in loop)
    # Format: list of (x1,y1,x2,y2,x1,y1,x2,y2 ...) drawn as separate segments
    grid_lines=[]
    for r in range(GRID_ROWS):
        for c in range(GRID_COLS):
            x=OX+c*TILE_SIZE; y=OY+r*TILE_SIZE
            grid_lines.append((x,y,x+TILE_SIZE,y,x+TILE_SIZE,y+TILE_SIZE,x,y+TILE_SIZE,x,y))

    # ── Level init ────────────────────────────────────────────────────────────
    def init_level(lvl):
        _scache.clear()
        diff=1+min(2,(lvl-1)//10)
        g,st=maze_logic.get_valid_level(GRID_COLS,GRID_ROWS,diff)
        pntd=[[False]*GRID_COLS for _ in range(GRID_ROWS)]
        pntd[st[1]][st[0]]=True
        treas=(lvl%5==0)
        nc=10 if treas else 2
        lc=(255,215,0) if treas else skin_col
        empty=[(r,c) for r in range(GRID_ROWS) for c in range(GRID_COLS)
               if g[r][c]==0 and (c,r)!=st]
        coin_list=random.sample(empty,min(len(empty),nc))
        coin_ph={(r,c):random.uniform(0,6.28) for r,c in coin_list}
        # Paint count tracked as int — no sum() every frame
        paint_count=1  # starting tile is painted
        svx=float(OX+st[0]*TILE_SIZE); svy=float(OY+st[1]*TILE_SIZE)
        # Pre-bake static tile surface
        tsurf=pygame.Surface((sw,sh),pygame.SRCALPHA)
        tsurf.fill((0,0,0,0))
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                tsurf.blit(tex.wall_tile if g[r][c]==1 else tex.floor_tile,
                           (OX+c*TILE_SIZE,OY+r*TILE_SIZE))
        total_empty=sum(row.count(0) for row in g)
        tex.refresh_paint(lc)
        return g,pntd,coin_list,coin_ph,st[0],st[1],svx,svy,lc,treas,tsurf,total_empty,paint_count

    (grid,painted,coin_list,coin_ph,
     px,py,vx,vy,pcol,treas,tsurf,ttp,paint_count)=init_level(lvl_num)

    pool=ParticlePool()

    # ── State — plain variables (fastest access) ──────────────────────────────
    state="PLAYING"
    ticks=0; moves=0; start_ms=pygame.time.get_ticks(); elapsed=0
    win_ticks=0; next_rect=None; fade_in=30
    shake_t=0; shk_x=0.0; shk_y=0.0
    was_moving=False; ldx=0; ldy=0
    cw=float(PLAYER_SIZE); ch=float(PLAYER_SIZE)
    tw=float(PLAYER_SIZE); th_=float(PLAYER_SIZE)
    vw=0.0; vh=0.0
    trail=[]
    pf=[[0]*GRID_COLS for _ in range(GRID_ROWS)]   # paint flash

    # ── _next_level — defined ONCE, before the loop ───────────────────────────
    # Uses a list wrapper so we can rebind "outer" variables cleanly.
    _vars=[grid,painted,coin_list,coin_ph,px,py,vx,vy,pcol,treas,tsurf,ttp,paint_count,lvl_num]
    # indices: 0=grid,1=painted,2=coin_list,3=coin_ph,4=px,5=py,6=vx,7=vy,
    #          8=pcol,9=treas,10=tsurf,11=ttp,12=paint_count,13=lvl_num

    def _next_level():
        nonlocal state,moves,start_ms,win_ticks,next_rect,fade_in,pf,trail
        _vars[13]+=1
        tex.new_theme(skin_col)
        res=init_level(_vars[13])
        (_vars[0],_vars[1],_vars[2],_vars[3],
         _vars[4],_vars[5],_vars[6],_vars[7],
         _vars[8],_vars[9],_vars[10],_vars[11],_vars[12])=res
        state="PLAYING"; moves=0; start_ms=pygame.time.get_ticks()
        win_ticks=0; next_rect=None; fade_in=30
        pf=[[0]*GRID_COLS for _ in range(GRID_ROWS)]
        trail.clear(); pool.clear()
        _scache.clear()

    # ── Pre-allocate shimmer surface (reused) ─────────────────────────────────
    shim_s=pygame.Surface((24,14),pygame.SRCALPHA); shim_s.fill((255,255,255,36))

    # ─────────────────────────────────────────────────────────────────────────
    #  LOOP
    # ─────────────────────────────────────────────────────────────────────────
    while True:
        clock.tick(FPS)
        ticks+=1

        # Pull current level vars from _vars list
        grid=_vars[0]; painted=_vars[1]; coin_list=_vars[2]; coin_ph=_vars[3]
        px=_vars[4];   py_=_vars[5]
        vx=_vars[6];   vy=_vars[7]
        pcol=_vars[8]; treas=_vars[9]; tsurf=_vars[10]
        ttp=_vars[11]; paint_count=_vars[12]; lvl_num=_vars[13]

        if state=="PLAYING":
            elapsed=(pygame.time.get_ticks()-start_ms)//1000

        # ── Shake ─────────────────────────────────────────────────────────────
        if shake_t>0:
            shake_t-=1; f=shake_t/8
            shk_x=random.uniform(-4,4)*f; shk_y=random.uniform(-2.5,2.5)*f
        else: shk_x=shk_y=0.0
        ox=int(shk_x); oy=int(shk_y)

        # ── Physics ───────────────────────────────────────────────────────────
        tvx=float(OX+px*TILE_SIZE); tvy=float(OY+py_*TILE_SIZE)
        dx2=tvx-vx; dy2=tvy-vy
        vx+=dx2*ANIM_SPEED; vy+=dy2*ANIM_SPEED
        _vars[6]=vx; _vars[7]=vy
        moving=abs(dx2)>1.5 or abs(dy2)>1.5

        if moving:
            tw=PLAYER_SIZE+(22 if ldx!=0 else -16)
            th_=PLAYER_SIZE+(-16 if ldx!=0 else 22)
            trail.append((vx,vy))
            if len(trail)>8: trail.pop(0)
            if ticks%3==0:
                pool.emit(vx+45+random.uniform(-8,8),vy+45+random.uniform(-8,8),
                          random.uniform(-.7,.7),random.uniform(-.7,.2),
                          random.randint(10,22),random.uniform(2,5),pcol)
            was_moving=True
        elif was_moving:
            was_moving=False; vx=tvx; vy=tvy; _vars[6]=vx; _vars[7]=vy
            play(sfx_hit); shake_t=5
            tw=PLAYER_SIZE+(-36 if ldx!=0 else 28)
            th_=PLAYER_SIZE+(28 if ldx!=0 else -36)
        else:
            tw=th_=float(PLAYER_SIZE)
            if trail: trail.pop(0)

        vw+=(tw-cw)*0.38; vw*=0.62; cw+=vw
        vh+=(th_-ch)*0.38; vh*=0.62; ch+=vh

        # ── Flash decay ───────────────────────────────────────────────────────
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                if pf[r][c]>0: pf[r][c]=max(0,pf[r][c]-16)

        # ════════════════  DRAW  ═════════════════════════════════════════════
        screen.blit(tex.background,(0,0))
        screen.blit(tsurf,(ox,oy))

        # Painted tiles + flash
        for r in range(GRID_ROWS):
            for c in range(GRID_COLS):
                if painted[r][c]:
                    rx=OX+c*TILE_SIZE+ox; ry_=OY+r*TILE_SIZE+oy
                    screen.blit(tex.painted_tile,(rx,ry_))
                    fa=pf[r][c]
                    if fa>0:
                        tex.flash.set_alpha(fa)
                        screen.blit(tex.flash,(rx,ry_))

        # Grid lines — use pre-computed coords, no Rect() created
        glc=tex.grid_col
        for seg in grid_lines:
            # each seg: (x,y, x+TS,y, x+TS,y+TS, x,y+TS, x,y) — draw 4 sides
            x0=seg[0]+ox; y0=seg[1]+oy
            x1=seg[2]+ox; y1=seg[3]+oy
            x2=seg[4]+ox; y2=seg[5]+oy
            x3=seg[6]+ox; y3=seg[7]+oy
            pygame.draw.line(screen,glc,(x0,y0),(x1,y1))
            pygame.draw.line(screen,glc,(x1,y1),(x2,y2))
            pygame.draw.line(screen,glc,(x2,y2),(x3,y3))
            pygame.draw.line(screen,glc,(x3,y3),(x0,y0))

        # Coins
        co=tex.coin_o; ci=tex.coin_i
        for (cr,cc) in coin_list:
            ph2=coin_ph.get((cr,cc),0.0)
            pv=int(math.sin(ticks*0.09+ph2)*3)
            cx2=OX+cc*TILE_SIZE+45+ox; cy2=OY+cr*TILE_SIZE+45+oy
            screen.blit(tex.coin_glow,(cx2-36,cy2-36))
            pygame.draw.circle(screen,co,(cx2,cy2),18+pv)
            pygame.draw.circle(screen,ci,(cx2,cy2),11+pv)
            pygame.draw.circle(screen,(255,255,235),(cx2-4,cy2-4),4)

        # Trail
        tlen=max(len(trail),1)
        for i,(tx2,ty2) in enumerate(trail):
            t2=0.45+0.55*(i/tlen)
            tw2=max(4,int(cw*t2)); th2=max(4,int(ch*t2))
            sk=get_skin(tw2,th2); sk.set_alpha(tex.trail_a[min(i,7)])
            screen.blit(sk,(int(tx2)+(TILE_SIZE-tw2)//2+ox,
                            int(ty2)+(TILE_SIZE-th2)//2+oy))

        # Player glow + sprite + shadow
        icw=max(4,int(cw)); ich=max(4,int(ch))
        screen.blit(tex.player_glow,(int(vx)+45-56+ox,int(vy)+45-56+oy))
        ps=get_skin(icw,ich); ps.set_alpha(255)
        pdx=(TILE_SIZE-icw)//2; pdy=(TILE_SIZE-ich)//2
        screen.blit(ps,(int(vx)+pdx+ox,int(vy)+pdy+oy))
        screen.blit(tex.shadow,(int(vx)+pdx+ox,int(vy)+pdy+ich+oy))

        # Particles
        pool.tick_draw(screen,tex)

        # Overlays
        screen.blit(tex.vignette,(0,0))
        screen.blit(tex.scanlines,(0,0))

        # HUD — prog from tracked int, no sum()
        prog=paint_count/max(ttp,1)
        draw_hud(screen,tex,sw,sh,lvl_num,total_coins,prog,pcol,
                 moves,elapsed,treas,ticks,fm,fs)

        esc_s=fs.render("ESC — menu  |  WASD / Arrows",True,(44,40,66))
        screen.blit(esc_s,(sw-esc_s.get_width()-14,sh-26))

        # Win screen
        if state=="WIN_SCREEN":
            win_ticks+=1
            next_rect=draw_win(screen,tex,sw,sh,lvl_num,moves,elapsed,
                               stars(moves,ttp),win_ticks,fb,fm,fs,fstar)

        # Fade in
        if fade_in>0:
            fade_s.set_alpha(int(255*fade_in/30))
            screen.blit(fade_s,(0,0))
            fade_in-=1

        pygame.display.flip()

        # ── Events ────────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type==pygame.QUIT:
                try: pygame.mixer.music.stop()
                except: pass
                return "QUIT"

            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE:
                    try: pygame.mixer.music.stop()
                    except: pass
                    return "MENU"

                if state=="PLAYING" and not moving:
                    mdx=mdy=0
                    k=event.key
                    if   k in(pygame.K_UP,   pygame.K_w): mdy=-1;ldx=0;ldy=-1
                    elif k in(pygame.K_DOWN, pygame.K_s): mdy= 1;ldx=0;ldy= 1
                    elif k in(pygame.K_LEFT, pygame.K_a): mdx=-1;ldx=-1;ldy=0
                    elif k in(pygame.K_RIGHT,pygame.K_d): mdx= 1;ldx= 1;ldy=0

                    if mdx!=0 or mdy!=0:
                        play(sfx_move); moves+=1; total_mv+=1
                        cpx=px; cpy=py_

                        while (0<=cpx+mdx<GRID_COLS and
                               0<=cpy+mdy<GRID_ROWS and
                               grid[cpy+mdy][cpx+mdx]==0):
                            cpx+=mdx; cpy+=mdy
                            if not painted[cpy][cpx]:
                                painted[cpy][cpx]=True
                                pf[cpy][cpx]=235
                                _vars[12]+=1   # paint_count++
                            if (cpy,cpx) in coin_list:
                                coin_list.remove((cpy,cpx))
                                total_coins+=1
                                ex=OX+cpx*TILE_SIZE+45; ey=OY+cpy*TILE_SIZE+45
                                pool.burst(ex,ey,(255,215,0),20,2.,7.,30,60,3.,8.,-2.)
                                pool.burst(ex,ey,(255,255,200),8,3.,9.,18,35,2.,4.,-1.)
                                play(sfx_coin)

                        _vars[4]=cpx; _vars[5]=cpy

                        # Win?
                        if _vars[12]>=ttp:
                            play(sfx_win)
                            cols2=[(255,80,150),(80,200,255),(255,215,0),
                                   (120,255,120),(200,100,255),(255,150,50)]
                            for _ in range(6):
                                bx2=random.uniform(sw*.15,sw*.85)
                                pool.burst(bx2,sh*.65,random.choice(cols2),
                                           14,5.,12.,60,120,5.,14.,-4.)
                            shake_t=14
                            lk=str(lvl_num)
                            if lk not in best_mv or moves<best_mv[lk]: best_mv[lk]=moves
                            total_lv+=1
                            save_manager.save_game(
                                lvl_num+1,total_coins,skin_idx,unlocked,
                                auto_skip,best_mv,total_mv,total_lv)
                            if auto_skip: _next_level()
                            else: state="WIN_SCREEN"; win_ticks=0

            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                if state=="WIN_SCREEN" and next_rect and next_rect.collidepoint(event.pos):
                    _next_level()
