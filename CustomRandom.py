from Config import *
import math


class CustomRandom:

    def __init__(self):
        self.byte_window = {'start': 0, 'end': 0}
        self.file = open('randomness.bin', 'rb')

    def get_random_leaf(self):
        required_bits = math.ceil(math.log2(LEAVES_NUMBER))
        new_end = math.ceil(math.log2(LEAVES_NUMBER) / 8)
        self.byte_window.update({'start': self.byte_window['end']})
        self.byte_window.update({'end': self.byte_window['end'] + new_end})
        # print(f'reading window {byte_window}')
        self.file.seek(self.byte_window['start'])
        byte_to_read = self.byte_window['end'] - self.byte_window['start']
        random_leaf = bin(int.from_bytes(self.file.read(byte_to_read), byteorder='big'))[2:].zfill(8 * byte_to_read)
        # print(random_leaf)
        random_leaf = LEAVES_OFFSET + int(random_leaf[:required_bits], 2)
        # assert LEAVES_OFFSET <= random_leaf < (LEAVES_OFFSET + LEAVES_NUMBER)
        return random_leaf

    '''
    def get_random_element(self, a_list,index=False):
        # no of byte to read and new upper bound of the byte_window
        new_end = math.ceil(math.log2(len(a_list)) / 8)
        self.byte_window.update({'start': self.byte_window['end']})
        self.byte_window.update({'end': self.byte_window['end'] + new_end})
        self.file.seek(self.byte_window['start'])
        byte_to_read = self.byte_window['end'] - self.byte_window['start']
        random_index = int.from_bytes(self.file.read(byte_to_read), byteorder='big') % len(a_list)
        if index:
            return random_index
        else:
            return a_list[random_index]
    '''

    def get_random_index(self, a_list, element=False):
        # no of byte to read and new upper bound of the byte_window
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
