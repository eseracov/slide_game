import json,os
SAVE_FILE="save_data.json"

def save_game(level,coins,skin_idx=0,unlocked=None,auto_skip=False,
              best_moves=None,total_moves=0,total_levels=0):
    if unlocked is None: unlocked=[0]
    if best_moves is None: best_moves={}
    with open(SAVE_FILE,"w") as f:
        json.dump({"level":level,"total_coins":coins,"skin_index":skin_idx,
                   "unlocked":unlocked,"auto_skip":auto_skip,"best_moves":best_moves,
                   "total_moves":total_moves,"total_levels":total_levels},f,indent=2)

def load_game():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE) as f: d=json.load(f)
            return(d.get("level",1),d.get("total_coins",0),d.get("skin_index",0),
                   d.get("unlocked",[0]),d.get("auto_skip",False),d.get("best_moves",{}),
                   d.get("total_moves",0),d.get("total_levels",0))
        except: pass
    return 1,0,0,[0],False,{},0,0

def reset_game():
    if os.path.exists(SAVE_FILE): os.remove(SAVE_FILE)
