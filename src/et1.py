"""Этап 1. Разбор команд ассемблера для варианта 24."""

import argparse
import re
import sys

LOAD = 3
READ = 0
STORE = 5
REVERSE = 6

COMMAND_SIZE = 4
OPCODE_BITS = 4
BITS = {LOAD: 23, READ: 14, STORE: 13, REVERSE: 13}

COMMANDS = {
    "acc=B": LOAD,
    "acc=mem[acc+B]": READ,
    "mem[B]=acc": STORE,
    "acc=bitreverse(mem[B])": REVERSE,
}


def parse_line(line, number):
    """Заменяет число на B и находит код команды по шаблону."""
    match = re.search(r"\d+", line)
    if not match:
        raise ValueError(f"Строка {number}: нет числа")

    text = match.group()
    pattern = line.replace(text, "B", 1)
    pattern = "".join(pattern.split())
    if pattern not in COMMANDS:
        raise ValueError(f"Строка {number}: неверная команда {line}")

    code = COMMANDS[pattern]
    value = int(text)
    if value >= 2 ** BITS[code]:
        raise ValueError(f"Строка {number}: слишком большое B")
    return code, value


def assemble(path):
    """Читает программу и возвращает список пар (A, B)."""
    program = []
    with open(path, encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):
            line = line.split("#")[0].strip().lower()
            if line:
                program.append(parse_line(line, number))
    return program


def get_args(description):
    """Получает пути к файлам и флаг тестового режима."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("source", help="Исходный файл .asm")
    parser.add_argument("output", help="Путь к .bin для этапа 2")
    parser.add_argument("--test", action="store_true", help="Показать тест")
    return parser.parse_args()


def main():
    """Выводит поля команд в тестовом режиме."""
    args = get_args("Этап 1. Разбор программы")
    program = assemble(args.source)
    if args.test:
        for code, value in program:
            print(f"(A={code}, B={value})")
    else:
        print("Количество команд:", len(program))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")
