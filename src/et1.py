import argparse
import csv
import re
import sys

LOAD = 3
READ = 0
STORE = 5
REVERSE = 6

COMMAND_SIZE = 4
OPCODE_BITS = 4
FIRST_ADDRESS = 0
BITS = {LOAD: 23, READ: 14, STORE: 13, REVERSE: 13}

COMMANDS = {
    "acc=B": LOAD,
    "acc=mem[acc+B]": READ,
    "mem[B]=acc": STORE,
    "acc=bitreverse(mem[B])": REVERSE,
}


def parse_line(line, number):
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
    program = []
    with open(path, encoding="utf-8-sig") as file:
        for number, line in enumerate(file, start=1):
            line = line.split("#")[0].strip().lower()
            if line:
                program.append(parse_line(line, number))
    return program


def encode(code, value):
    word = (value << OPCODE_BITS) | code
    return word.to_bytes(COMMAND_SIZE, "little")


def save_program(program, path, test):
    with open(path, "wb") as file:
        for code, value in program:
            data = encode(code, value)
            file.write(data)
            if test:
                print(", ".join(f"0x{byte:02X}" for byte in data))


def decode(data):
    if len(data) != COMMAND_SIZE:
        raise ValueError("Неполная команда в конце файла")
    word = int.from_bytes(data, "little")
    code = word & 0x0F
    value = word >> OPCODE_BITS
    if code not in BITS:
        raise ValueError(f"Неизвестный код операции: {code}")
    if value >= 2 ** BITS[code]:
        raise ValueError("Число B выходит за границы поля")
    return code, value


def execute(path):
    memory = {}
    acc = 0
    with open(path, "rb") as file:
        while True:
            data = file.read(COMMAND_SIZE)
            if not data:
                break
            code, value = decode(data)
            if code == LOAD:
                acc = value
            elif code == READ:
                acc = memory.get(acc + value, 0)
            elif code == STORE:
                memory[value] = acc
            else:
                raise ValueError("Выполнение bitreverse() относится к этапу 4")
    return memory


def save_dump(memory, path, start, end):
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["address", "value"])
        for address in range(start, end + 1):
            writer.writerow([address, memory.get(address, 0)])


def get_args():
    parser = argparse.ArgumentParser(description="УВМ, вариант 24")
    parser.add_argument("source", help="Входной файл")
    parser.add_argument("output", help="Выходной файл")
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--test", action="store_true", help="Вывести байты")
    modes.add_argument("--run", nargs=2, type=int, metavar=("START", "END"),
                       help="Выполнить программу и сохранить указанные ячейки")
    return parser.parse_args()


def main():
    args = get_args()
    if args.run:
        start, end = args.run
        if not FIRST_ADDRESS <= start <= end:
            raise ValueError("Нужен диапазон 0 <= start <= end")
        memory = execute(args.source)
        save_dump(memory, args.output, start, end)
        print("Дамп памяти сохранён в", args.output)
        return

    program = assemble(args.source)
    save_program(program, args.output, args.test)
    print("Количество команд:", len(program))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")