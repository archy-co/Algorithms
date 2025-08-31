import itertools
from pulp import LpProblem, LpVariable, LpMinimize, lpSum, PULP_CBC_CMD

def calculate_distance(route, distance_matrix):
    total_distance = 0
    for i in range(len(route) - 1):
        total_distance += distance_matrix[route[i]][route[i+1]]
    total_distance += distance_matrix[route[-1]][route[0]]
    return total_distance

def tsp_brute_force(distance_matrix):
    """
    Метод повного перебору
    """
    n = len(distance_matrix)
    cities = range(n)
    min_distance = float('inf')
    best_route = None

    for perm in itertools.permutations(cities):
        distance = calculate_distance(perm, distance_matrix)
        if distance < min_distance:
            min_distance = distance
            best_route = perm

    return best_route, min_distance

def solve_tsp_lin_prog(distance_matrix):
    """
    Метод лінійного програмування
    """
    num_cities = len(distance_matrix)

    problem = LpProblem("TSP", LpMinimize)

    # Якшо маршрут проходить від міста i до міста j, то x_ij=1
    x = {
        (i, j): LpVariable(f"x_{i}_{j}", cat="Binary")
        for i in range(num_cities) for j in range(num_cities) if i != j
    }

    problem += lpSum(distance_matrix[i][j] * x[i, j] for i in range(num_cities) for j in range(num_cities) if i != j)

    # Кожне місто має рівно одну вхідну та вихідну дугу
    for j in range(num_cities):
        problem += lpSum(x[i, j] for i in range(num_cities) if i != j) == 1

    for i in range(num_cities):
        problem += lpSum(x[i, j] for j in range(num_cities) if i != j) == 1

    solver = PULP_CBC_CMD(msg=False)
    problem.solve(solver)

    solution = [(i, j) for i in range(num_cities) for j in range(num_cities) if i != j and x[i, j].value() == 1]

    return solution, problem.objective.value()


if __name__ == '__main__':
    distance_matrix = [
        [0, 10, 15, 20],
        [10, 0, 35, 25],
        [15, 35, 0, 30],
        [20, 25, 30, 0]
    ]

    # best_route, min_distance = tsp_brute_force(distance_matrix)
    # print("Найкращий маршрут:", best_route)
    # print("Мінімальна відстань:", min_distance)

    solution, total_distance = solve_tsp_lin_prog(distance_matrix)
    print("Маршрут:", solution)
    print("Загальна відстань:", total_distance)