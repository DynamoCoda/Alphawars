import os
import random
import time
import msvcrt

WIDTH = 40
HEIGHT = 20

PLAYER = '@'
WALL = '#'
FLOOR = '.'
ENEMY = 'e'
BOSS = 'B'
STAIRS = '>'
LOOT = '$'

ARROW = '-'
SPELL = '*'

weapons = [
    {"name":"Sword","damage":5,"range":1},
    {"name":"Bow","damage":3,"range":6},
    {"name":"Magic","damage":6,"range":8}
]

weapon_index = 0

player = {
"x":WIDTH//2,
"y":HEIGHT//2,
"hp":30,
"loot":0
}

floor_level = 1

enemies = []
projectiles = []
loot_positions = []
boss = None
stairs = None


def clear():
    os.system("cls")


def generate_map():
    game_map=[[FLOOR for _ in range(WIDTH)] for _ in range(HEIGHT)]

    for _ in range(WIDTH*HEIGHT//4):
        x=random.randint(0,WIDTH-1)
        y=random.randint(0,HEIGHT-1)
        if (x,y)!=(player["x"],player["y"]):
            game_map[y][x]=WALL

    return game_map


def spawn_enemies(game_map):
    enemies.clear()

    count = 6 + floor_level

    for _ in range(count):
        while True:
            x=random.randint(0,WIDTH-1)
            y=random.randint(0,HEIGHT-1)
            if game_map[y][x]==FLOOR:
                enemies.append({"x":x,"y":y,"hp":8})
                break


def spawn_boss(game_map):
    global boss

    if floor_level % 5 != 0:
        boss=None
        return

    while True:
        x=random.randint(0,WIDTH-1)
        y=random.randint(0,HEIGHT-1)
        if game_map[y][x]==FLOOR:
            boss={"x":x,"y":y,"hp":60}
            break


def spawn_loot(game_map):
    loot_positions.clear()

    for _ in range(5):
        x=random.randint(0,WIDTH-1)
        y=random.randint(0,HEIGHT-1)
        if game_map[y][x]==FLOOR:
            loot_positions.append((x,y))


def spawn_stairs(game_map):
    global stairs

    while True:
        x=random.randint(0,WIDTH-1)
        y=random.randint(0,HEIGHT-1)
        if game_map[y][x]==FLOOR:
            stairs=(x,y)
            break


def draw(game_map):
    clear()

    for y in range(HEIGHT):
        row=""

        for x in range(WIDTH):

            visible = abs(player["x"]-x)<=6 and abs(player["y"]-y)<=6

            if not visible:
                row+="?"
                continue

            if x==player["x"] and y==player["y"]:
                row+=PLAYER

            elif boss and x==boss["x"] and y==boss["y"]:
                row+=BOSS

            elif any(e["x"]==x and e["y"]==y for e in enemies):
                row+=ENEMY

            elif (x,y)==stairs:
                row+=STAIRS

            elif (x,y) in loot_positions:
                row+=LOOT

            elif any(p["x"]==x and p["y"]==y for p in projectiles):
                row+=next(p["symbol"] for p in projectiles if p["x"]==x and p["y"]==y)

            else:
                row+=game_map[y][x]

        print(row)

    print()
    print("HP:",player["hp"]," Loot:",player["loot"]," Floor:",floor_level)
    print("Weapon:",weapons[weapon_index]["name"])
    print("Move=WASD | Shoot=Arrow keys | Attack=Space | Switch=Q/E | Quit=X")


def move_projectiles(game_map):

    remove=[]

    for p in projectiles:

        nx=p["x"]+p["dx"]
        ny=p["y"]+p["dy"]

        if nx<0 or ny<0 or nx>=WIDTH or ny>=HEIGHT:
            remove.append(p)
            continue

        if game_map[ny][nx]==WALL:
            remove.append(p)
            continue

        p["x"]=nx
        p["y"]=ny

        if nx==player["x"] and ny==player["y"]:
            player["hp"]-=p["damage"]
            remove.append(p)

        for e in enemies:
            if e["x"]==nx and e["y"]==ny:
                e["hp"]-=p["damage"]
                remove.append(p)

        if boss and nx==boss["x"] and ny==boss["y"]:
            boss["hp"]-=p["damage"]
            remove.append(p)

    for r in remove:
        if r in projectiles:
            projectiles.remove(r)


def enemy_ai(game_map):

    for e in enemies:

        dx=player["x"]-e["x"]
        dy=player["y"]-e["y"]

        step_x=(dx>0)-(dx<0)
        step_y=(dy>0)-(dy<0)

        if random.random()<0.7:
            if game_map[e["y"]][e["x"]+step_x]!=WALL:
                e["x"]+=step_x
        else:
            if game_map[e["y"]+step_y][e["x"]]!=WALL:
                e["y"]+=step_y

        if e["x"]==player["x"] and e["y"]==player["y"]:
            player["hp"]-=1

        if random.random()<0.05:
            shoot(e["x"],e["y"],step_x,step_y,1,ARROW)


def boss_ai():

    if not boss:
        return

    dx=player["x"]-boss["x"]
    dy=player["y"]-boss["y"]

    step_x=(dx>0)-(dx<0)
    step_y=(dy>0)-(dy<0)

    boss["x"]+=step_x
    boss["y"]+=step_y

    if random.random()<0.2:
        shoot(boss["x"],boss["y"],step_x,step_y,2,SPELL)


def shoot(x,y,dx,dy,damage,symbol):

    projectiles.append({
        "x":x,
        "y":y,
        "dx":dx,
        "dy":dy,
        "damage":damage,
        "symbol":symbol
    })


def player_attack():

    dmg=weapons[weapon_index]["damage"]
    rng=weapons[weapon_index]["range"]

    for e in enemies:
        if abs(e["x"]-player["x"])<=rng and abs(e["y"]-player["y"])<=rng:
            e["hp"]-=dmg

    if boss and abs(boss["x"]-player["x"])<=rng and abs(boss["y"]-player["y"])<=rng:
        boss["hp"]-=dmg


def next_floor(game_map):

    global floor_level

    if (player["x"],player["y"])==stairs:
        floor_level+=1
        start_new_floor()


def start_new_floor():

    game_map=generate_map()

    spawn_enemies(game_map)
    spawn_boss(game_map)
    spawn_loot(game_map)
    spawn_stairs(game_map)

    player["x"]=WIDTH//2
    player["y"]=HEIGHT//2

    game_loop(game_map)


def game_loop(game_map):

    global weapon_index

    while True:

        enemy_ai(game_map)
        boss_ai()
        move_projectiles(game_map)

        enemies[:] = [e for e in enemies if e["hp"]>0]

        draw(game_map)

        if player["hp"]<=0:
            print("YOU DIED")
            return

        if msvcrt.kbhit():

            key=msvcrt.getch()

            if key==b'w':
                if game_map[player["y"]-1][player["x"]]!=WALL:
                    player["y"]-=1

            elif key==b's':
                if game_map[player["y"]+1][player["x"]]!=WALL:
                    player["y"]+=1

            elif key==b'a':
                if game_map[player["y"]][player["x"]-1]!=WALL:
                    player["x"]-=1

            elif key==b'd':
                if game_map[player["y"]][player["x"]+1]!=WALL:
                    player["x"]+=1

            elif key==b' ':
                player_attack()

            elif key==b'q':
                weapon_index=(weapon_index-1)%len(weapons)

            elif key==b'e':
                weapon_index=(weapon_index+1)%len(weapons)

            elif key==b'x':
                return

            elif key==b'\xe0':
                arrow=msvcrt.getch()

                if arrow==b'H': shoot(player["x"],player["y"],0,-1,3,ARROW)
                if arrow==b'P': shoot(player["x"],player["y"],0,1,3,ARROW)
                if arrow==b'K': shoot(player["x"],player["y"],-1,0,3,ARROW)
                if arrow==b'M': shoot(player["x"],player["y"],1,0,3,ARROW)

        if (player["x"],player["y"]) in loot_positions:
            player["loot"]+=1
            loot_positions.remove((player["x"],player["y"]))

        next_floor(game_map)

        time.sleep(0.08)


def start():

    game_map=generate_map()

    spawn_enemies(game_map)
    spawn_boss(game_map)
    spawn_loot(game_map)
    spawn_stairs(game_map)

    game_loop(game_map)


print("Alphawars")
input("Press Enter to start")
start()