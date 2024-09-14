from Main.Config import *
import math
import importlib.resources


class EndOfFileError(Exception):
    # Custom exception to signal the end of available randomness files.
    pass


class CustomRandom:
    def __init__(self):
        # Initializes the custom random number generator.
        # Loads binary files containing random data.
        self.file_names = ['randomness' + str(i) + '.bin' for i in range(1, 11)]
        self.current_file_index = 0
        self.byte_window = {'start': 0, 'end': 0}
        self.file = self._open_current_file()
        self.random_bits = ''

    def _open_current_file(self):
        # Opens the current binary file based on the current file index.
        if self.current_file_index < len(self.file_names):
            try:
                return importlib.resources.open_binary('Randomness', self.file_names[self.current_file_index])
            except FileNotFoundError:
                raise EndOfFileError(f"File not found: {self.file_names[self.current_file_index]}")
        else:
            raise EndOfFileError("No more files available")

    def _switch_to_next_file(self):
        # Switches to the next file in the sequence when the current file is exhausted.
        self.current_file_index += 1
        if self.current_file_index >= len(self.file_names):
            raise EndOfFileError("No more files available")
        self.byte_window = {'start': 0, 'end': 0}
        self.file = self._open_current_file()

    def read_byte(self):
        # Reads the required number of bytes from the current file and converts them to binary.
        while True:
            try:
                # Calculate the number of bytes needed to cover the range of LEAVES_NUMBER.
                new_end = math.ceil(math.log2(LEAVES_NUMBER) / 8)
                self.byte_window.update({'start': self.byte_window['end']})
                self.byte_window.update({'end': self.byte_window['end'] + new_end})
                self.file.seek(self.byte_window['start'])
                byte_to_read = self.byte_window['end'] - self.byte_window['start']
                byte_data = self.file.read(byte_to_read)

                # Raise an error if the file ends before enough bytes are read.
                if len(byte_data) < byte_to_read:
                    raise EndOfFileError("End of file reached before reading enough bytes")

                # Convert byte data to a binary string and append it to random_bits.
                byte = bin(int.from_bytes(byte_data, byteorder='big'))[2:].zfill(8 * byte_to_read)
                self.random_bits += byte
                return self.random_bits
            except EndOfFileError:
                # If an error occurs, switch to the next file.
                self._switch_to_next_file()

    def get_and_remove_n_bits(self, required_bits):
        # Retrieves and removes the specified number of bits from the random bits pool.
        try:
            while len(self.random_bits) < required_bits:
                self.read_byte()
        except EndOfFileError:
            # If no more bits can be read, print a message and return None.
            print("No more random bits available, reached end of all randomness sources.")
            return None
        # Extract the required bits and remove them from the pool.
        bits = self.random_bits[:required_bits]
        self.random_bits = self.random_bits[required_bits:]
        return bits

    def get_rand(self, collection=None, element=False):
        # Generates a random value. If a collection is provided, return an index or element from it.
        if collection is None:
            required_bits = int(math.log2(LEAVES_NUMBER))
            bits = self.get_and_remove_n_bits(required_bits)
            if bits is None:
                return None
            # Calculate a random leaf within the range defined by LEAVES_NUMBER and LEAVES_OFFSET.
            random_leaf = LEAVES_OFFSET + int(bits, 2)
            return random_leaf
        else:
            length = len(collection)
            required_bits = math.ceil(math.log2(length))
            if required_bits == 0:
                random_index = 0
            else:
                bits = self.get_and_remove_n_bits(required_bits)
                if bits is None:
                    return None
                # Select a random index or element from the collection.
                random_index = int(bits, 2) % length
            if element:
                return collection[random_index]
            else:
                return random_index
