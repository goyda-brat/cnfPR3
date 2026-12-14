#python src/et1.py tests/copy.asm copy.bin
#python src/et1.py copy.bin dump.csv --run 10 19
#Get-Content dump.csv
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