from collections import deque

def solve_bfs(start_state, jug_capacities, target_volume):
    queue = deque([(start_state, [])])
    visited = {tuple(start_state)}
    iterations = 0
    
    while queue and iterations < 4000:
        iterations += 1
        curr, path = queue.popleft()
        if target_volume in curr:
            return path[0] if path else None
            
        for i in range(len(jug_capacities)):
            for j in range(len(jug_capacities)):
                if i != j:
                    next_state = list(curr)
                    space = jug_capacities[j] - next_state[j]
                    amount = min(next_state[i], space)
                    if amount > 0:
                        next_state[i] -= amount
                        next_state[j] += amount
                        if tuple(next_state) not in visited:
                            visited.add(tuple(next_state))
                            queue.append((next_state, path + [(i, j)]))
    return None

def get_oracle_hint(jug_volumes, jug_capacities, target_volume):
    best_move = solve_bfs(jug_volumes, jug_capacities, target_volume)
    if best_move:
        from_j, to_j = best_move
        return f"Pour from the {jug_capacities[from_j]}L Flask into the {jug_capacities[to_j]}L Flask."
    return "The combination is magical. Try shifting manually!"