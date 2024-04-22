from Config import *
from random import randint

'''
   class that represents the position map stored by the client
   position map is a simple dictionary that map block_id (each real block is identified by its id) to a random path
   (leaves)
'''


class PositionMap:

    # Main constructor that firstly initialize the data structure then assign a random path to each bloCK
    def __init__(self):
        self.position_map = {block_id: -1 for block_id in range(REAL_BLOCKS_NUMBER)}
        self.setup()

    def __str__(self):
        return f'[POSITION MAP INFO]: {self.position_map}'

    # Method that assign a random leaf to store the data
    def setup(self):
        for i in range(REAL_BLOCKS_NUMBER):
            self.position_map[i] = randint(LEAVES_OFFSET, BUCKETS_NUMBER - 1)

    def set_path(self, block_id, path):
        self.position_map.update({block_id: path})

    def get_path(self, block_id):
        return self.position_map.get(block_id)
