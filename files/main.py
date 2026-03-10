import pygame, sys
import menu, options, skins, game

def fade(screen, ms=200):
    w,h=screen.get_size()
    ov=pygame.Surface((w,h)); ov.fill((0,0,0))
    for i in range(16):
        ov.set_alpha(int((i/16)*255))
        screen.blit(ov,(0,0)); pygame.display.flip()
        pygame.time.delay(ms//16)

def main():
    pygame.init()
    pygame.mixer.pre_init(44100,-16,2,512); pygame.mixer.init()
    info=pygame.display.Info()
    screen=pygame.display.set_mode((info.current_w,info.current_h),pygame.FULLSCREEN)
    pygame.display.set_caption("SLIDE")

    state="MENU"; prev=None
    while state!="QUIT":
        if prev is not None and prev!=state: fade(screen,180)
        prev=state
        if   state=="MENU":    state=menu.run_menu(screen)
        elif state=="GAME":    state=game.run_game(screen)
        elif state=="OPTIONS": state=options.run_options(screen)
        elif state=="SKINS":   state=skins.run_skins(screen)
        else: break
    fade(screen,320); pygame.quit(); sys.exit()

if __name__=="__main__": main()
