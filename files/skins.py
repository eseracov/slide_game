import pygame, math, random
import save_manager

def run_skins(screen):
    sw,sh=screen.get_size(); clock=pygame.time.Clock()
    f_title=pygame.font.Font(None,72); f_sub=pygame.font.Font(None,34)
    f_btn=pygame.font.Font(None,38);   f_small=pygame.font.Font(None,26)
    f_price=pygame.font.Font(None,30)

    lvl,coins,sel,unlocked,auto_skip,best_mv,total_mv,total_lv=save_manager.load_game()

    try: sheet=pygame.image.load("dist/Slide/skins_sheet.png").convert_alpha()
    except: return "MENU"

    COLS=8; RS=5; DS=76; GAP=12; COST=10; SKIN_SIZE=90
    skins=[]
    for i in range(COLS*RS):
        c,r=i%COLS,i//COLS
        s=pygame.Surface((SKIN_SIZE,SKIN_SIZE),pygame.SRCALPHA)
        s.blit(sheet,(0,0),(c*SKIN_SIZE,r*SKIN_SIZE,SKIN_SIZE,SKIN_SIZE))
        skins.append(s)
    scaled_n=[pygame.transform.smoothscale(s,(DS,DS)) for s in skins]
    dark=pygame.Surface((DS,DS),pygame.SRCALPHA); dark.fill((0,0,0,168))

    gw=COLS*(DS+GAP)-GAP; sx0=(sw-gw)//2; sy0=165
    bg=pygame.Surface((sw,sh)); bg.fill((8,8,14))
    rng2=random.Random(99)
    for _ in range(140):
        x=rng2.randint(0,sw-1);y=rng2.randint(0,sh-1);br=rng2.randint(48,165)
        pygame.draw.circle(bg,(br,br,min(255,br+28)),(x,y),rng2.randint(1,2))

    title_s=f_title.render("SKIN  SHOP",True,(200,168,255))
    hint_s=f_small.render("Click to equip or buy  ·  Locked = 10 coins",True,(50,46,74))
    back_rect=pygame.Rect(36,sh-72,132,50)
    back_s=f_btn.render("← BACK",True,(215,200,255))
    rand_rect=pygame.Rect(sw-200,sh-72,165,50)
    rand_s=f_btn.render("🎲 RANDOM",True,(255,215,80))

    pvx=sw-218; pvy=sy0
    pvbg=pygame.Surface((196,256),pygame.SRCALPHA); pvbg.fill((16,14,30,215))
    pygame.draw.rect(pvbg,(58,46,98,200),(0,0,196,256),1,border_radius=14)
    pv_lbl=f_small.render("PREVIEW",True,(108,96,148))

    scales=[1.0]*len(skins); vels=[0.0]*len(skins)
    notif=""; ntimer=0; ncol=(100,220,130)
    PVSZ=136; ticks=0

    while True:
        clock.tick(60); ticks+=1; mx,my=pygame.mouse.get_pos(); hov_s=-1
        screen.blit(bg,(0,0))
        coin_s=f_sub.render(f"✦  {coins} coins",True,(255,214,76))
        screen.blit(title_s,title_s.get_rect(center=(sw//2,66)))
        screen.blit(coin_s,coin_s.get_rect(center=(sw//2,108)))

        for i in range(len(skins)):
            r2,c2=i//COLS,i%COLS
            bx=sx0+c2*(DS+GAP); by=sy0+r2*(DS+GAP)
            br2=pygame.Rect(bx,by,DS,DS)
            hov=br2.collidepoint(mx,my)
            if hov: hov_s=i
            is_sel=(i==sel); is_unl=(i in unlocked)
            tgt=1.15 if(hov or is_sel) else 1.0
            vels[i]+=(tgt-scales[i])*.35; vels[i]*=.58; scales[i]+=vels[i]
            s2=scales[i]; ssw=int(DS*s2); ssh=int(DS*s2)
            dr2=pygame.Rect(bx+(DS-ssw)//2,by+(DS-ssh)//2,ssw,ssh)
            if is_sel:
                pa=int(140+80*math.sin(ticks*.07))
                gs=pygame.Surface((ssw+14,ssh+14),pygame.SRCALPHA)
                pygame.draw.rect(gs,(160,100,255,pa),(0,0,ssw+14,ssh+14),2,border_radius=12)
                screen.blit(gs,(dr2.x-7,dr2.y-7))
            elif hov:
                hs=pygame.Surface((ssw+8,ssh+8),pygame.SRCALPHA)
                pygame.draw.rect(hs,(180,165,230,55),(0,0,ssw+8,ssh+8),1,border_radius=10)
                screen.blit(hs,(dr2.x-4,dr2.y-4))
            img=pygame.transform.scale(scaled_n[i],(ssw,ssh))
            if not is_unl:
                dl=pygame.transform.scale(dark,(ssw,ssh)); img=img.copy(); img.blit(dl,(0,0))
            screen.blit(img,dr2)
            bc=(168,112,255) if is_sel else (56,50,84) if not hov else (112,104,150)
            pygame.draw.rect(screen,bc,dr2,2,border_radius=8)
            if not is_unl:
                ps2=f_price.render(f"🔒{COST}",True,(215,194,90))
                screen.blit(ps2,ps2.get_rect(center=dr2.center))

        pv_idx=hov_s if hov_s>=0 else sel
        screen.blit(pvbg,(pvx-18,pvy-10))
        screen.blit(pv_lbl,pv_lbl.get_rect(center=(pvx+80,pvy+14)))
        pv_img=pygame.transform.smoothscale(skins[pv_idx],(PVSZ,PVSZ))
        bob=int(math.sin(ticks*.065)*6) if pv_idx==sel else 0
        screen.blit(pv_img,(pvx+10,pvy+32+bob))
        st3=("EQUIPPED" if pv_idx==sel else "UNLOCKED" if pv_idx in unlocked else f"COST: {COST}")
        sc3=((90,215,118) if pv_idx==sel else (172,155,218) if pv_idx in unlocked else (255,196,76))
        screen.blit(f_small.render(st3,True,sc3),f_small.render(st3,True,sc3).get_rect(center=(pvx+80,pvy+200)))
        screen.blit(f_small.render(f"Skin #{pv_idx+1}",True,(72,65,102)),
                    f_small.render(f"Skin #{pv_idx+1}",True,(72,65,102)).get_rect(center=(pvx+80,pvy+222)))

        bh4=back_rect.collidepoint(mx,my)
        pygame.draw.rect(screen,(92,56,152) if bh4 else (56,36,94),back_rect,border_radius=10)
        screen.blit(back_s,back_s.get_rect(center=back_rect.center))
        rh=rand_rect.collidepoint(mx,my)
        pygame.draw.rect(screen,(160,120,20) if rh else (110,85,15),rand_rect,border_radius=10)
        screen.blit(rand_s,rand_s.get_rect(center=rand_rect.center))

        if ntimer>0:
            ntimer-=1; ns=f_sub.render(notif,True,ncol); ns.set_alpha(min(255,ntimer*9))
            screen.blit(ns,ns.get_rect(center=(sw//2,sh-50)))
        screen.blit(hint_s,hint_s.get_rect(center=(sw//2,sh-26)))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type==pygame.QUIT: return "QUIT"
            if event.type==pygame.KEYDOWN and event.key==pygame.K_ESCAPE: return "MENU"
            if event.type==pygame.MOUSEBUTTONDOWN and event.button==1:
                if back_rect.collidepoint(mx,my): return "MENU"
                if rand_rect.collidepoint(mx,my):
                    if len(unlocked)>1:
                        choices=[s2 for s2 in unlocked if s2!=sel]
                        sel=random.choice(choices if choices else unlocked)
                    elif unlocked: sel=unlocked[0]
                    notif="Random skin equipped!"; ncol=(255,215,80); ntimer=110
                    save_manager.save_game(lvl,coins,sel,unlocked,auto_skip,best_mv,total_mv,total_lv)
                    continue
                for i in range(len(skins)):
                    r2,c2=i//COLS,i%COLS
                    rect2=pygame.Rect(sx0+c2*(DS+GAP),sy0+r2*(DS+GAP),DS,DS)
                    if rect2.collidepoint(mx,my):
                        if i in unlocked: sel=i; notif="Skin equipped!"; ncol=(90,215,132)
                        elif coins>=COST: coins-=COST;unlocked.append(i);sel=i;notif=f"Purchased!"; ncol=(255,196,76)
                        else: notif=f"Need {COST} coins!"; ncol=(255,92,92)
                        ntimer=110
                        save_manager.save_game(lvl,coins,sel,unlocked,auto_skip,best_mv,total_mv,total_lv)
                        break
