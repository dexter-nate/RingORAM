from Config import *
import math


class CustomRandom:

    def __init__(self):
        self.byte_window = {'start': 0, 'end': 0}
        self.file = open('randomness.bin', 'rb')
        self.random_bits = ''

    def read_byte(self):
        new_end = math.ceil(math.log2(LEAVES_NUMBER) / 8)
        self.byte_window.update({'start': self.byte_window['end']})
        self.byte_window.update({'end': self.byte_window['end'] + new_end})
        self.file.seek(self.byte_window['start'])
        byte_to_read = self.byte_window['end'] - self.byte_window['start']
        byte = bin(int.from_bytes(self.file.read(byte_to_read), byteorder='big'))[2:].zfill(8 * byte_to_read)
        self.random_bits += byte
        return self.random_bits

    def get_and_remove_n_bits(self, required_bits):
        if len(self.random_bits) < required_bits:
            self.read_byte()
        bits = self.random_bits[:required_bits]
        self.random_bits = self.random_bits[required_bits:]
        return bits

    def get_rand(self, collection=None, element=False):
        if collection is None:
            required_bits = int(math.log2(LEAVES_NUMBER))
            bits = self.get_and_remove_n_bits(required_bits)
            random_leaf = LEAVES_OFFSET + int(bits, 2)
            return random_leaf
        else:
            length = len(collection)
            required_bits = math.ceil(math.log2(length))
            if required_bits == 0:
                random_index = 0
            else:
                bits = self.get_and_remove_n_bits(required_bits)
                random_index = int(bits, 2) % length
            if element:
                return collection[random_index]
            else:
                return random_index

    """"
    def get_random_leaf(self):
        required_bits = math.ceil(math.log2(LEAVES_NUMBER))
        new_end = math.ceil(math.log2(LEAVES_NUMBER) / 8)
        self.byte_window.update({'start': self.byte_window['end']})
        self.byte_window.update({'end': self.byte_window['end'] + new_end})
        self.file.seek(self.byte_window['start'])
        byte_to_read = self.byte_window['end'] - self.byte_window['start']
        random_leaf = bin(int.from_bytes(self.file.read(byte_to_read), byteorder='big'))[2:].zfill(8 * byte_to_read)
        random_leaf = LEAVES_OFFSET + int(random_leaf[:required_bits], 2)
        return random_leaf

    def get_random(self, a_list, element=False):
        new_end = math.ceil(math.log2(len(a_list)) / 8)
        self.byte_window.update({'start': self.byte_window['end']})
        self.byte_window.update({'end': self.byte_window['end'] + new_end})
        self.file.seek(self.byte_window['start'])
        byte_to_read = self.byte_window['end'] - self.byte_window['start']
        random_index = int.from_bytes(self.file.read(byte_to_read), byteorder='big') % len(a_list)
        if element:
            return a_list[random_index]
        else:
            return random_index
        """


"""
custom_rand = CustomRandom()

for _ in range(3):
    bits = custom_rand.get_rand()
    print(f'bits: {bits}')
for _ in range(3):
    bits = custom_rand.get_rand([1, 2, 3, 4, 5, 6, 7, 8])
    print(f'bits: {bits}')
"""