import pygame, math, random
import save_manager

def run_menu(screen):
    sw,sh=screen.get_size()
    clock=pygame.time.Clock()
    f_title=pygame.font.Font(None,130)
    f_sub  =pygame.font.Font(None,34)
    f_btn  =pygame.font.Font(None,46)
    f_small=pygame.font.Font(None,28)

    lvl,coins,_,unlocked,_2,_3,_4,total_lv=save_manager.load_game()

    # Pre-bake star background
    bg=pygame.Surface((sw,sh)); bg.fill((8,8,14))
    rng=random.Random(77)
    for _ in range(200):
        x=rng.randint(0,sw-1);y=rng.randint(0,sh-1);br=rng.randint(50,180)
        pygame.draw.circle(bg,(br,br,min(255,br+40)),(x,y),rng.randint(1,2))

    # Orb helper
    def bake_orb(rad,col,a=55):
        s=pygame.Surface((rad*2,rad*2),pygame.SRCALPHA)
        for rr in range(rad,0,-2):
            t=rr/rad; al=int(a*(1-t*t))
            pygame.draw.circle(s,(*col,al),(rad,rad),rr)
        return s

    orb_specs=[(int(sw*.12),int(sh*.15),200,(100,50,220),-.20, .15,0.),
               (int(sw*.80),int(sh*.70),170,(220,60,130), .18,-.22,1.2),
               (int(sw*.50),int(sh*.28),140,( 50,160,240),-.14, .18,2.5),
               (int(sw*.25),int(sh*.82),120,(220,120, 50), .22, .12,4.0),
               (int(sw*.88),int(sh*.22),110,(140, 60,200),-.16,-.14,5.3)]
    orbs=[[ox,oy,orad,ocol,ovx,ovy,oph] for ox,oy,orad,ocol,ovx,ovy,oph in orb_specs]
    orb_surfs=[bake_orb(d[2],d[3]) for d in orb_specs]
    orb_layer=pygame.Surface((sw,sh),pygame.SRCALPHA)

    BW,BH=320,64; cx=sw//2
    DEFS=[("PLAY","GAME",(55,185,95)),("SKINS","SKINS",(195,130,45)),
          ("OPTIONS","OPTIONS",(60,120,240)),("QUIT","QUIT",(205,48,65))]
    by0=sh//2-20
    btns=[]
    for i,(lbl,st,col) in enumerate(DEFS):
        rect=pygame.Rect(cx-BW//2,by0+i*(BH+14),BW,BH)
        gloss=pygame.Surface((BW-12,BH//3),pygame.SRCALPHA); gloss.fill((255,255,255,26))
        btns.append(dict(label=lbl,state=st,color=col,rect=rect,
                         lbl_s=f_btn.render(lbl,True,(255,255,255)),
                         gloss=gloss,scale=1.0,vel=0.0))

    title_y=int(sh*.22)
    title_s=f_title.render("SLIDE",True,(222,182,255))
    glow_s =f_title.render("SLIDE",True,(120,60,240))
    sub_s  =f_sub.render("A  SLIDING  PUZZLE  GAME",True,(125,108,165))
    stat_s =f_small.render(f"Level {lvl}  ·  {coins} coins  ·  {total_lv} cleared",
                            True,(85,78,118))
    hint_s =f_small.render("ENTER / SPACE to play",True,(55,50,82))
    ver_s  =f_small.render("v2.1",True,(42,38,62))

    ticks=0
    while True:
        clock.tick(60); ticks+=1
        mx,my=pygame.mouse.get_pos()
        screen.blit(bg,(0,0))

        orb_layer.fill((0,0,0,0))
        for i,od in enumerate(orbs):
            od[0]+=od[4]; od[1]+=od[5]; od[6]+=.006
            r2=od[2]
            if od[0]<-r2: od[0]=sw+r2
            if od[0]>sw+r2: od[0]=-r2
            if od[1]<-r2: od[1]=sh+r2
            if od[1]>sh+r2: od[1]=-r2
            orb_layer.blit(orb_surfs[i],(int(od[0])-r2,int(od[1])-r2))
        screen.blit(orb_layer,(0,0))

        ga=int(65+50*math.sin(ticks*.032))
        gc=glow_s.copy(); gc.set_alpha(ga)
        for g2 in(6,4,2): screen.blit(gc,title_s.get_rect(center=(cx+g2,title_y+g2)))
        screen.blit(title_s,title_s.get_rect(center=(cx,title_y)))
        screen.blit(sub_s,  sub_s.get_rect(center=(cx,title_y+76)))
        pygame.draw.line(screen,(75,52,145),(cx-100,title_y+100),(cx+100,title_y+100),1)
        screen.blit(stat_s, stat_s.get_rect(center=(cx,title_y+118)))

        for b in btns:
            hov=b["rect"].collidepoint(mx,my)
            tgt=1.065 if hov else 1.0
            b["vel"]+=(tgt-b["scale"])*.35; b["vel"]*=.58; b["scale"]+=b["vel"]
            s2=b["scale"]; bsw=int(BW*s2); bsh=int(BH*s2)
            dr=pygame.Rect(cx-bsw//2,b["rect"].centery-bsh//2,bsw,bsh)
            if hov:
                gs=pygame.Surface((bsw+26,bsh+22),pygame.SRCALPHA)
                pygame.draw.rect(gs,(*b["color"],int(60+30*math.sin(ticks*.09))),
                                 (0,0,bsw+26,bsh+22),border_radius=18)
                screen.blit(gs,(dr.x-13,dr.y-11))
            pygame.draw.rect(screen,b["color"],dr,border_radius=14)
            gscaled=pygame.transform.scale(b["gloss"],(bsw-12,max(1,bsh//3)))
            screen.blit(gscaled,(dr.x+6,dr.y+5))
            screen.blit(b["lbl_s"],b["lbl_s"].get_rect(center=dr.center))

        screen.blit(hint_s,hint_s.get_rect(center=(cx,sh-50)))
        screen.blit(ver_s,(sw-54,sh-28))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type==pygame.QUIT: return "QUIT"
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE: return "QUIT"
                if event.key in(pygame.K_RETURN,pygame.K_SPACE): return "GAME"
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                for b in btns:
                    if b["rect"].collidepoint(mx,my): return b["state"]
