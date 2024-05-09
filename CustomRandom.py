from Config import *
import math

with open('randomness.bin', 'rb') as file:

    byte_window = {'start': 0, 'end': 0}

    def get_random_leaf():
        required_bits = math.ceil(math.log2(LEAVES_NUMBER))
        new_end = math.ceil(math.log2(LEAVES_NUMBER)/8)
        byte_window.update({'start': byte_window['end']})
        byte_window.update({'end': byte_window['end'] + new_end})
        #print(f'reading window {byte_window}')
        file.seek(byte_window['start'])
        byte_to_read = byte_window['end'] - byte_window['start']
        random_leaf = bin(int.from_bytes(file.read(byte_to_read), byteorder='big'))[2:].zfill(8 * byte_to_read)
        #print(random_leaf)
        res = LEAVES_OFFSET + int(random_leaf[:required_bits], 2)
        assert LEAVES_OFFSET <= res < (LEAVES_OFFSET + LEAVES_NUMBER)
        return LEAVES_OFFSET + int(random_leaf[:required_bits], 2)


    def get_random_index(l):
        required_bits = math.ceil(math.log2(len(l)))
        new_end = math.ceil(math.log2(len(l)) / 8)
        byte_window.update({'start': byte_window['end']})
        byte_window.update({'end': byte_window['end'] + new_end})
        #print(f'reading window {byte_window}')
        file.seek(byte_window['start'])
        byte_to_read = byte_window['end'] - byte_window['start']
        random_bits = bin(int.from_bytes(file.read(byte_to_read), byteorder='big'))[2:].zfill(8 * byte_to_read)
        random_index = int(random_bits[:required_bits], 2) % len(l)
        return random_index

    l = [get_random_leaf() for _ in range(500)]
    print(f'no of leaves {LEAVES_NUMBER}')
    print(f'tree heigh: {TREE_HEIGHT}')
    print(f'leaves offset :{LEAVES_OFFSET}')
    print(f'total nodes and leaves : {BUCKETS_NUMBER}')
    print(f'start {min(l)}')
    print(f'end {max(l)}')