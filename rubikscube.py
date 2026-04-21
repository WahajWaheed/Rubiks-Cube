import heapq
import time
import random
import sys

MOVES = {
    'U' : [2,0,3,1, 8,9,6,7, 20,21,10,11, 12,13,14,15, 4,5,18,19, 16,17,22,23],
    "U'": [1,3,0,2, 16,17,6,7, 4,5,10,11, 12,13,14,15, 20,21,18,19, 8,9,22,23],
    'D' : [0,1,2,3, 4,5,18,19, 8,9,6,7, 14,12,15,13, 16,17,22,23, 20,21,10,11],
    "D'": [0,1,2,3, 4,5,10,11, 8,9,22,23, 13,15,12,14, 16,17,6,7, 20,21,18,19],
    'F' : [0,1,19,17, 6,4,7,5, 2,9,3,11, 10,8,14,15, 16,12,18,13, 20,21,22,23],
    "F'": [0,1,8,10, 5,7,4,6, 13,9,12,11, 17,19,14,15, 16,3,18,2, 20,21,22,23],
    'B' : [9,11,2,3, 4,5,6,7, 8,15,10,14, 12,13,18,16, 1,17,0,19, 22,20,23,21],
    "B'": [18,16,2,3, 4,5,6,7, 8,0,10,1, 12,13,9,11, 15,17,14,19, 21,23,20,22],
    'R' : [0,5,2,7, 4,13,6,15, 10,8,11,9, 12,22,14,20, 16,17,18,19, 3,21,1,23],
    "R'": [0,22,2,20, 4,1,6,3, 9,11,8,10, 12,5,14,7, 16,17,18,19, 15,21,13,23],
    'L' : [23,1,21,3, 0,5,2,7, 8,9,10,11, 4,13,6,15, 18,16,19,17, 20,14,22,12],
    "L'": [4,1,6,3, 12,5,14,7, 8,9,10,11, 23,13,21,15, 17,19,16,18, 20,2,22,0],
}

ALL_MOVES = list(MOVES.keys())
DEFAULT_STATE = "WWWWRRRRGGGGYYYYOOOOBBBB"

class Cube:
    def __init__(self, state_str=None):
        if state_str is None:
            raw = DEFAULT_STATE
        else:
            raw = state_str.replace(" ", "")
        if len(raw) != 24:
            raise ValueError(f"State must have 24 characters, got {len(raw)}.")
        self.state = tuple(raw)

    def is_goal(self):
        s = self.state
        for i in range(0, 24, 4):
            if len(set(s[i:i+4])) != 1:
                return False
        return True

    def apply_move(self, move):
        perm = MOVES[move]
        new_cube = Cube.__new__(Cube)
        new_cube.state = tuple(self.state[perm[i]] for i in range(24))
        return new_cube

    def successors(self):
        return [(m, self.apply_move(m)) for m in ALL_MOVES]

    def display(self):
        s = self.state
        print()
        print(f"          U")
        print(f"       {s[0]} {s[1]}")
        print(f"       {s[2]} {s[3]}")
        print(f"  L       F       R       B")
        print(f" {s[16]} {s[17]}   {s[4]} {s[5]}   {s[8]} {s[9]}   {s[20]} {s[21]}")
        print(f" {s[18]} {s[19]}   {s[6]} {s[7]}   {s[10]} {s[11]}   {s[22]} {s[23]}")
        print(f"          D")
        print(f"       {s[12]} {s[13]}")
        print(f"       {s[14]} {s[15]}")
        print()

    def state_str(self):
        s = self.state
        return (f"{''.join(s[0:4])} {''.join(s[4:8])} {''.join(s[8:12])} "
                f"{''.join(s[12:16])} {''.join(s[16:20])} {''.join(s[20:24])}")

    def __eq__(self, other):
        return self.state == other.state

    def __hash__(self):
        return hash(self.state)

def heuristic(cube):
    s = cube.state
    misplaced = 0
    for i in range(0, 24, 4):
        face = s[i:i+4]
        counts = {}
        for c in face:
            counts[c] = counts.get(c, 0) + 1
        misplaced += 4 - max(counts.values())
    return (misplaced + 3) // 4

def a_star(start):
    start_time = time.time()
    
    counter = 0
    start_node = (heuristic(start), 0, 0, start.state, None, None)
    open_heap = [start_node]
    closed = {}
    nodes_generated = 1
    nodes_expanded = 0

    while open_heap:
        node = heapq.heappop(open_heap)
        f, _, g, state, parent, move = node

        if state in closed and closed[state] <= g:
            continue
        closed[state] = g

        cube = Cube.__new__(Cube)
        cube.state = state

        if cube.is_goal():
            elapsed = time.time() - start_time
            path = []
            cur = node
            while cur[5] is not None:
                path.append(cur[5])
                cur = cur[4]
            path.reverse()
            return path, nodes_generated, nodes_expanded, elapsed

        nodes_expanded += 1

        for mv, child_cube in cube.successors():
            new_g = g + 1
            if child_cube.state in closed and closed[child_cube.state] <= new_g:
                continue
            h = heuristic(child_cube)
            counter += 1
            heapq.heappush(open_heap,
                (new_g + h, counter, new_g, child_cube.state, node, mv))
            nodes_generated += 1

    elapsed = time.time() - start_time
    return None, nodes_generated, nodes_expanded, elapsed

def human_play(cube):
    move_history = []
    start_time = time.time()

    print("\n  Available moves: F F' B B' R R' L L' U U' D D'")
    print("  Commands: 'undo' | 'hint' | 'solve' | 'quit'")

    while True:
        cube.display()
        print(f"  Moves made so far : {len(move_history)}  {' -> '.join(move_history) if move_history else '(none)'}")
        print(f"  Heuristic h(n)    : {heuristic(cube)}")

        if cube.is_goal():
            elapsed = time.time() - start_time
            print("=" * 50)
            print("  CONGRATULATIONS! You solved the cube!")
            print(f"  Total moves : {len(move_history)}")
            print(f"  Time taken  : {elapsed:.1f} s")
            print(f"  Your moves  : {' -> '.join(move_history)}")
            print("=" * 50)
            return

        raw = input("  Your move: ").strip()

        if raw == '':
            continue

        elif raw.lower() == 'quit':
            print("  Quitting. Goodbye!")
            return

        elif raw.lower() == 'undo':
            if not move_history:
                print("  Nothing to undo.")
            else:
                undone = move_history.pop()
                if undone.endswith("'"):
                    reverse = undone[:-1]
                else:
                    reverse = undone + "'"
                cube = cube.apply_move(reverse)
                print(f"  Undid move [{undone}]")

        elif raw.lower() == 'hint':
            print("  Computing hint ...")
            path, _, _, _ = a_star(cube)
            if path:
                print(f"  Hint: try move [{path[0]}]  (full solution: {' -> '.join(path)})")
            else:
                print("  No solution found.")

        elif raw.lower() == 'solve':
            print("  Handing over to A* solver ...")
            path, nodes_gen, nodes_exp, elapsed = a_star(cube)
            if path is None:
                print("  No solution found.")
                return
            current = cube
            for i, mv in enumerate(path, 1):
                current = current.apply_move(mv)
                print(f"\n  Step {i}: [{mv}]")
                current.display()
            print("=" * 50)
            print(f"  A* solved it in {len(path)} move(s): {' -> '.join(path)}")
            print(f"  Nodes generated : {nodes_gen}")
            print(f"  Nodes expanded  : {nodes_exp}")
            print(f"  Time elapsed    : {elapsed:.4f} s")
            print("=" * 50)
            return

        elif raw in MOVES:
            cube = cube.apply_move(raw)
            move_history.append(raw)

        else:
            print(f"  Unknown input '{raw}'. Valid moves: {' '.join(ALL_MOVES)}")

def main():
    print("=" * 50)
    print("              Rubik's Cube")
    print("=" * 50)

    if len(sys.argv) > 1:
        state_str = " ".join(sys.argv[1:])
        try:
            cube = Cube(state_str)
        except ValueError as e:
            print(f"Error: {e}")
            sys.exit(1)
    else:
        print("\nEnter cube state (format: WWWW RRRR GGGG YYYY OOOO BBBB)")
        print("Press Enter to use a scrambled example.")
        state_str = input("State: ").strip()
        if not state_str:
            cube = Cube()
            random.seed(7)
            scramble_moves = [random.choice(ALL_MOVES) for _ in range(5)]
            for m in scramble_moves:
                cube = cube.apply_move(m)
            print(f"Scramble moves: {' '.join(scramble_moves)}")
        else:
            try:
                cube = Cube(state_str)
            except ValueError as e:
                print(f"Error: {e}")
                sys.exit(1)

    print("\nCurrent cube:")
    cube.display()
    print(f"State string : {cube.state_str()}")
    print(f"Is goal      : {cube.is_goal()}")

    if cube.is_goal():
        print("Cube is already solved!")
        return

    print("\nHow would you like to solve it?")
    print("  1. Let A* solve it automatically")
    print("  2. Solve it yourself (with optional hints)")
    choice = input("Choice (1 or 2): ").strip()

    if choice == '1':
        print("\nRunning A* search ...")
        path, nodes_gen, nodes_exp, elapsed = a_star(cube)

        if path is None:
            print("No solution found.")
            return

        print("\n" + "=" * 50)
        print(f"  SOLUTION  ({len(path)} move(s))")
        print("=" * 50)

        current = cube
        for i, move in enumerate(path, 1):
            current = current.apply_move(move)
            print(f"\nStep {i}: [{move}]")
            current.display()

        print("=" * 50)
        print(f"  Move sequence  : {' -> '.join(path)}")
        print(f"  Moves to solve : {len(path)}")
        print(f"  Nodes generated: {nodes_gen}")
        print(f"  Nodes expanded : {nodes_exp}")
        print(f"  Time elapsed   : {elapsed:.4f} s")
        print("=" * 50)

    elif choice == '2':
        human_play(cube)

    else:
        print("Invalid choice. Exiting.")

if __name__ == '__main__':
    main()