# Исходный массив в ячейках 10-14
ACC = 7
MEM[10] = ACC
ACC = 12
MEM[11] = ACC
ACC = 3
MEM[12] = ACC
ACC = 25
MEM[13] = ACC
ACC = 9
MEM[14] = ACC

# Копирование в ячейки 15-19
ACC = 10
ACC = MEM[ACC + 0]
MEM[15] = ACC

ACC = 10
ACC = MEM[ACC + 1]
MEM[16] = ACC

ACC = 10
ACC = MEM[ACC + 2]
MEM[17] = ACC

ACC = 10
ACC = MEM[ACC + 3]
MEM[18] = ACC

ACC = 10
ACC = MEM[ACC + 4]
MEM[19] = ACC
