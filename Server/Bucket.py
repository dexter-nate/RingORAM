import Config
import Block
from random import randint

'''
Class that represent bucket in the binary tree
'''


class Bucket:
    # main constructor that creates an empty bucket that will be initialize from server storage with dummy and real data
    # current_real_block refers to the number of blocks with real data and validity set to true
    # read_time is the number of time the bucket is accessed to read dummy nor real block

    def __init__(self, bucket_id):
        self.blocks = [Block(i, i) for i in range(BUCKET_SIZE - 1)]
        self.bucket_id = bucket
        # metadata
        self.current_real_block = 0
        self.read_time = 0

    def __str__(self):
        return f'[BUCKET {self.bucket_id} INFO]  real block store at time:{self.current_real_block}'

    # function that validate all blocks (real and non) inside the bucket bucket_index,after the early reshuffle procedure
    def validate_all(self):
        self.blocks = [block.validate() for block in self.blocks]

    # function that search for a real block by its block_id if not found,it returns a random selected dummy block
    def get_block(self, block_id):
        self.read_time += 1
        if self.current_real_block == 0:
            return get_random_dummy

        block_to_return = [block for block in self.block if block.id == block_id]
        if not block_to_return:
            return get_random_dummy
        else:
            block_to_return[0].invalidate()
            return block_to_return[0]

    # function that read sequentially a random valid dummy ,starting from a random position
    def get_random_dummy(self):
        starting_pos = rndint(BUCKET_SIZE - 1)

        while not self.block[starting_pos].is_valid():
            starting_pos += 1 % BUCKET_SIZE

        self.blocks[starting_pos].invalidate()
        return self.blocks[starting_pos]
