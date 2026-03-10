import pygame, math
import save_manager

def draw_toggle(screen,rect,on):
    pygame.draw.rect(screen,(50,190,90) if on else (50,48,72),rect,border_radius=rect.height//2)
    kx=rect.right-rect.height//2-3 if on else rect.left+rect.height//2+3
    kr=rect.height//2-3
    pygame.draw.circle(screen,(228,226,240),(kx,rect.centery),kr)
    pygame.draw.circle(screen,(255,255,255),(kx-2,rect.centery-2),kr//3)

def run_options(screen):
    sw,sh=screen.get_size(); clock=pygame.time.Clock()
    f_title=pygame.font.Font(None,80); f_label=pygame.font.Font(None,40)
    f_btn=pygame.font.Font(None,42);   f_small=pygame.font.Font(None,28)
    f_desc=pygame.font.Font(None,30)

    lvl,coins,skin_idx,unlocked,auto_skip,best_mv,total_mv,total_lv=save_manager.load_game()
    cx=sw//2; pw,ph=580,510
    pr=pygame.Rect(cx-pw//2,sh//2-ph//2,pw,ph)

    panel=pygame.Surface((pw,ph),pygame.SRCALPHA)
    panel.fill((16,14,28,218))
    pygame.draw.rect(panel,(62,50,108,200),(0,0,pw,ph),2,border_radius=20)

    gridbg=pygame.Surface((sw,sh)); gridbg.fill((8,8,14))
    for xi in range(0,sw,60): pygame.draw.line(gridbg,(15,15,23),(xi,0),(xi,sh))
    for yi in range(0,sh,60): pygame.draw.line(gridbg,(15,15,23),(0,yi),(sw,yi))

    tog=pygame.Rect(pr.right-112,pr.y+124,86,42)
    bw2,bh2=212,54
    r_btn=pygame.Rect(cx-bw2-12,pr.bottom-86,bw2,bh2)
    b_btn=pygame.Rect(cx+12,pr.bottom-86,bw2,bh2)

    confirm=False; ctimer=0
    title_s=f_title.render("OPTIONS",True,(200,168,255))
    al_s=f_label.render("Auto-Skip Levels",True,(220,210,242))
    ad_s=f_desc.render("Jump to next level automatically",True,(112,102,145))
    sh_s=f_label.render("Statistics",True,(158,136,200))
    hint_s=f_small.render("ESC — back",True,(52,48,78))
    back_s=f_btn.render("BACK",True,(215,205,255))
    div=(42,36,70)

    ticks=0
    while True:
        clock.tick(60); ticks+=1; mx,my=pygame.mouse.get_pos()
        screen.blit(gridbg,(0,0)); screen.blit(panel,pr)
        screen.blit(title_s,title_s.get_rect(center=(cx,pr.y+50)))
        pygame.draw.line(screen,div,(pr.x+28,pr.y+80),(pr.right-28,pr.y+80),1)
        screen.blit(al_s,(pr.x+30,pr.y+112)); screen.blit(ad_s,(pr.x+30,pr.y+150))
        draw_toggle(screen,tog,auto_skip)

        sy=pr.y+206
        pygame.draw.line(screen,div,(pr.x+28,sy-8),(pr.right-28,sy-8),1)
        screen.blit(sh_s,(pr.x+30,sy))
        rows=[("Current Level",str(lvl)),("Total Coins",str(coins)),
              ("Levels Cleared",str(total_lv)),("Total Moves",str(total_mv)),
              ("Skins Unlocked",f"{len(unlocked)} / 40")]
        for i,(k,v) in enumerate(rows):
            ry=sy+38+i*36
            screen.blit(f_small.render(k,True,(130,120,165)),(pr.x+30,ry))
            vs=f_small.render(v,True,(212,196,255))
            screen.blit(vs,(pr.right-30-vs.get_width(),ry))

        rh=r_btn.collidepoint(mx,my)
        rc=(192,36,40) if confirm else (118,40,56) if rh else (78,32,46)
        rl="CONFIRM RESET" if confirm else "RESET SAVE"
        pygame.draw.rect(screen,rc,r_btn,border_radius=12)
        rs=f_btn.render(rl,True,(255,194,194))
        screen.blit(rs,rs.get_rect(center=r_btn.center))
        if confirm and ctimer>0: ctimer-=1
        elif confirm: confirm=False

        bh3=b_btn.collidepoint(mx,my)
        pygame.draw.rect(screen,(78,62,128) if bh3 else (52,42,92),b_btn,border_radius=12)
        screen.blit(back_s,back_s.get_rect(center=b_btn.center))
        screen.blit(hint_s,hint_s.get_rect(center=(cx,sh-28)))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type==pygame.QUIT: return "QUIT"
            if event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE: return "MENU"
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                if tog.collidepoint(mx,my):
                    auto_skip=not auto_skip
                    save_manager.save_game(lvl,coins,skin_idx,unlocked,auto_skip,best_mv,total_mv,total_lv)
                if r_btn.collidepoint(mx,my):
                    if confirm:
                        save_manager.reset_game()
                        lvl=1;coins=0;skin_idx=0;unlocked=[0]
                        auto_skip=False;best_mv={};total_mv=0;total_lv=0;confirm=False
                    else: confirm=True; ctimer=180
                if b_btn.collidepoint(mx,my): return "MENU"
