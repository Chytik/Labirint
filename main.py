from random import random as rnd
rnd()


def generate_maze(height: int, width: int) -> list[list[int]]:

    sets: list[list[int]] = [[r * width + c for c in range(width)] for r in range(height)]
    set_size: list[int] = [1] * height * width

    def find(case_number: int) -> int:
        r, c = divmod(case_number, width)
        if sets[r][c] != case_number:
            sets[r][c] = find(sets[r][c])
        return sets[r][c]

    def union(case1: int, case2: int) -> None:
        path1: int = find(case1)
        path2: int = find(case2)
        if path1 == path2:
            return
        if set_size[path1] < set_size[path2]:
            path1, path2 = path2, path1
        set_size[path1] += set_size[path2]
        r, c = divmod(path2, width)
        sets[r][c] = path1

    maze: list[list[int]] = [[3] * width for _ in range(height)]

    for r in range(height):
        for c in range(width - 1):
            current: int = r * width + c
            right: int = current + 1
            if r == height - 1 or find(current) != find(right):
                if r < height - 1 and rnd() > 0.5:
                    continue
                union(current, right)
                maze[r][c] -= 1

        if r == height - 1:
            break

        dict_sets: dict[int, list[int]] = {}
        for c in range(width):
            path: int = find(r * width + c)
            dict_sets.setdefault(path, []).append(c)

        for c in dict_sets.values():
            go_down: int = c[int(rnd() * len(c))]
            maze[r][go_down] -= 2

    return maze

#print(generate_maze(10, 10))

def save_maze(filename: str, maze: list[list[int]]) -> None:
    with open(filename, "wb") as f:
        data: bytes = bytes([len(maze), len(maze[0])])
        for row in maze:
            data += bytes(row)
        f.write(data)


def read_maze(filename: str) -> None:
    with open(filename, 'rb') as f:
        # Читаем высоту и ширину
        height = f.read(1)[0]
        width = f.read(1)[0]

        # Читаем данные лабиринта
        maze = []
        for _ in range(height):
            row = list(f.read(width))
            maze.append(row)

        return maze

def draw_maze(maze: list[list[int]], way: list[tuple[int, int]]) -> None:
    def right_wall(r: int, c: int) -> bool:
        return (maze[r][c] & 1) != 0

    def bottom_wall(r: int, c: int) -> bool:
        return (maze[r][c] & 2) != 0

    symbols: dict[tuple[int, int, int, int], str] = {
        (0, 0, 0, 0): ' ', (0, 0, 0, 1): '╶', (0, 0, 1, 0): '╴', (0, 0, 1, 1): '─',
        (0, 1, 0, 0): '╷', (0, 1, 0, 1): '┌', (0, 1, 1, 0): '┐', (0, 1, 1, 1): '┬',
        (1, 0, 0, 0): '╵', (1, 0, 0, 1): '└', (1, 0, 1, 0): '┘', (1, 0, 1, 1): '┴',
        (1, 1, 0, 0): '│', (1, 1, 0, 1): '├', (1, 1, 1, 0): '┤', (1, 1, 1, 1): '┼',
    }

    print("   ", end="")
    for c in range(len(maze[0])):
        print(f"{c:^4}", end="")
    print()

    print("  ┌", end="")
    for c in range(len(maze[0]) - 1):
        if right_wall(0, c):
            print("───┬", end="")
        else:
            print("────", end="")
    print("───┐")

    for r in range(len(maze)):
        print(f"{r:<2}│", end="")
        for c in range(len(maze[0])):
            if (r, c) in way:
                symbol: str = "x"
            else:
                symbol: str = "·"
            if right_wall(r, c) or c == len(maze[0]) - 1:
                print(f" {symbol} │", end="")
            else:
                print(f" {symbol}  ", end="")
        print()

        if r < len(maze) - 1:
            if bottom_wall(r, 0):
                print("  ├", end="")
            else:
                print("  │", end="")

            for c in range(len(maze[0])):
                if bottom_wall(r, c):
                    line: str = "───"
                else:
                    line: str = "   "

                top: bool = right_wall(r, c)
                bottom: bool = right_wall(r + 1, c) if (r + 1) < len(maze) else False
                left: bool = bottom_wall(r, c)
                right: bool = bottom_wall(r, c + 1) if (c + 1) < len(maze[0]) else False
                key: tuple[int, int, int, int] = (int(top), int(bottom), int(left), int(right))
                symbol: str = symbols.get(key, ' ')
                print(line + symbol, end="")
            print()
        else:
            print("  └", end="")
            for c in range(len(maze[0]) - 1):
                if right_wall(len(maze) - 1, c):
                    print("───┴", end="")
                else:
                    print("────", end="")
            print("───┘")


# Данную ячейку не изменять!!!
def get_maze_way(maze: list[list[int]], start: tuple[int, int], stop: tuple[int, int]) -> list[tuple[int, int]]:
    """
    :param maze: лабиринт
    :param start: стартовая точка
    :param stop: конечная точка
    :return: список ходов
    """

    # Получаем размеры лабиринта
    height: int = len(maze)
    width: int = len(maze[0])

    # Если flags[i][j] == True - ячейку i, j не проходили
    flags: list[list[bool]] = [[True for j in range(height)] for i in range(height)]

    # Рекурсивная функция backtracking
    def step(i: int, j: int) -> list[tuple[int, int]]:
        """
        :param i: строка
        :param j: столбец
        :return: список ходов
        """
        # Если не конечная точка
        if stop != (i, j):
            # Отмечаем текущую ячейку как пройденную
            flags[i][j] = False

            # Идем на все четыре стороны
            up = (step(i - 1, j)
                  if i > 0 and flags[i - 1][j] and ~maze[i - 1][j] & 2
                  else [])

            down = (step(i + 1, j)
                    if i < height - 1 and flags[i + 1][j] and ~maze[i][j] & 2
                    else [])

            left = (step(i, j - 1)
                    if j > 0 and flags[i][j - 1] and ~maze[i][j - 1] & 1
                    else [])

            right = (step(i, j + 1)
                     if j < width - 1 and flags[i][j + 1] and ~maze[i][j] & 1
                     else [])

            # Выбираем кратчайший путь, пустой путь считается самым длинным
            res = min((up, down, left, right),
                      key=lambda x: a if (a := len(x)) else height * width)

            # Отмечаем текущую ячейку как непройденную
            flags[i][j] = True
            # Если путь не пуст, то добавляем текущую точку
            return [(i, j)] + res if len(res) else []
        else:
            # Дошли до конца
            return [stop]

    return step(*start)


# Генерируем лабиринт
maze = generate_maze(10, 10)
# Сохраняем его в файл
save_maze('my.maze', maze)
# Читаем из файла
maze = read_maze('my.maze')
# Строим путь
way = get_maze_way(maze, (0, 0), (0, 9))
# Отображаем результат
draw_maze(maze, way)
