#python src/et1.py tests/spec.asm spec.bin --test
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


def get_args():
    parser = argparse.ArgumentParser(description="УВМ, вариант 24")
    parser.add_argument("source", help="Входной файл")
    parser.add_argument("output", help="Выходной файл")
    parser.add_argument("--test", action="store_true", help="Вывести байты")
    return parser.parse_args()


def main():
    args = get_args()
    program = assemble(args.source)
    save_program(program, args.output, args.test)
    print("Количество команд:", len(program))


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f"Ошибка: {error}")
