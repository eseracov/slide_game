import random
from collections import deque

def generate_random_grid(cols,rows,wall_density=0.22):
    grid=[[0]*cols for _ in range(rows)]
    for r in range(rows):
        for c in range(cols):
            if random.random()<wall_density: grid[r][c]=1
    return grid

def _slide_reachable(grid,cols,rows,start):
    sx,sy=start; stops={(sx,sy)}; painted={(sx,sy)}; q=deque([(sx,sy)])
    while q:
        cx,cy=q.popleft()
        for dx,dy in[(0,1),(0,-1),(1,0),(-1,0)]:
            tx,ty=cx,cy
            while 0<=tx+dx<cols and 0<=ty+dy<rows and grid[ty+dy][tx+dx]==0:
                tx+=dx; ty+=dy; painted.add((tx,ty))
            if (tx,ty) not in stops: stops.add((tx,ty)); q.append((tx,ty))
    return stops,painted

def is_solvable(grid,cols,rows,start):
    emp=sum(row.count(0) for row in grid)
    _,p=_slide_reachable(grid,cols,rows,start)
    return len(p)==emp

def get_valid_level(cols,rows,difficulty=1):
    density={1:0.18,2:0.24,3:0.30}.get(difficulty,0.22)
    while True:
        grid=generate_random_grid(cols,rows,density)
        empty=[(c,r) for r in range(rows) for c in range(cols) if grid[r][c]==0]
        if len(empty)<6: continue
        if all(is_solvable(grid,cols,rows,s) for s in empty):
            return grid,random.choice(empty)
