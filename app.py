from flask import Flask, request, jsonify, render_template
from collections import deque

app = Flask(__name__)
ROWS, COLS = 20, 20

# ---------- Helpers ----------
def get_neighbors(r, c, grid):
    dirs = [(1,0),(-1,0),(0,1),(0,-1)]
    res = []
    for dr, dc in dirs:
        nr, nc = r+dr, c+dc
        if 0<=nr<ROWS and 0<=nc<COLS and not grid[nr][nc]['isWall']:
            res.append((nr,nc))
    return res

# ---------- BFS ----------
def bfs(grid, start, end):
    q = deque([start])
    parent = {}
    vis = set([start])

    while q:
        r,c = q.popleft()
        if (r,c)==end: break

        for nr,nc in get_neighbors(r,c,grid):
            if (nr,nc) not in vis:
                vis.add((nr,nc))
                parent[(nr,nc)] = (r,c)
                q.append((nr,nc))

    return reconstruct(parent, start, end)

# ---------- DFS ----------
def dfs(grid, start, end):
    stack=[start]
    parent={}
    vis=set([start])

    while stack:
        r,c=stack.pop()
        if (r,c)==end: break

        for nr,nc in get_neighbors(r,c,grid):
            if (nr,nc) not in vis:
                vis.add((nr,nc))
                parent[(nr,nc)]=(r,c)
                stack.append((nr,nc))

    return reconstruct(parent,start,end)

# ---------- A* ----------
def heuristic(a,b): return abs(a[0]-b[0])+abs(a[1]-b[1])

def astar(grid,start,end):
    open_list=[start]
    parent={}
    g={start:0}

    while open_list:
        open_list.sort(key=lambda x:g.get(x,999)+heuristic(x,end))
        r,c=open_list.pop(0)

        if (r,c)==end: break

        for nr,nc in get_neighbors(r,c,grid):
            temp=g[(r,c)]+1
            if temp<g.get((nr,nc),999):
                g[(nr,nc)]=temp
                parent[(nr,nc)]=(r,c)
                open_list.append((nr,nc))

    return reconstruct(parent,start,end)

# ---------- Hill Climb ----------
def hill(grid,start,end):
    current=start
    path=[current]

    while True:
        neighbors=get_neighbors(current[0],current[1],grid)
        if not neighbors: break

        next_node=min(neighbors,key=lambda x:heuristic(x,end))
        if heuristic(next_node,end)>=heuristic(current,end): break

        current=next_node
        path.append(current)

        if current==end: break

    return path

# ---------- Path Reconstruct ----------
def reconstruct(parent,start,end):
    if end not in parent: return [start]

    path=[end]
    while path[-1]!=start:
        path.append(parent[path[-1]])
    path.reverse()
    return path

# ---------- ROUTE ----------
@app.route('/multi_ai', methods=['POST'])
def multi_ai():
    data=request.get_json()

    grid=data['grid']
    player=(data['player']['row'], data['player']['col'])
    bots=data['bots']

    result={}

    for name,bot in bots.items():
        start=(bot['row'],bot['col'])

        if name=='bfs': path=bfs(grid,start,player)
        elif name=='dfs': path=dfs(grid,start,player)
        elif name=='astar': path=astar(grid,start,player)
        else: path=hill(grid,start,player)

        if len(path)>1:
            result[name]={'row':path[1][0],'col':path[1][1]}
        else:
            result[name]={'row':start[0],'col':start[1]}

    return jsonify(result)

@app.route('/')
def home():
    return render_template('index.html')

if __name__=='__main__':
    app.run(debug=True)



