from Server.Block import *
from Config import BUCKET_SIZE

'''
Class that represent bucket in the binary tree
'''


class Bucket:

    # main constructor that creates an empty bucket that will be initialized from server storage with dummy
    # and real data
    # current_real_block refers to the number of blocks with real data and validity set to true
    # count is the number of time the bucket is accessed to read dummy nor real block

    def __init__(self):
        self.blocks = [Block(-1, 0) for _ in range(BUCKET_SIZE)]
        self.count = 0
        self.current_real_blocks = 0
        self.dummies_pos = list(range(BUCKET_SIZE))
        self.real_pos = {}

    def __str__(self):
        block_str = "\n".join(str(block) for block in self.blocks)
        return (f"Count: {self.count}, Current Real Blocks: {self.current_real_blocks}, Real Positions: {self.real_pos}"
                f", Dummy Positions: {self.dummies_pos}\nBlocks:\n{block_str}")

    # Function that validate all blocks (real and no) inside the bucket bucket_index,after the early reshuffle procedure
    def validate_all(self):
        for block in self.blocks:
            block.validate()

    def reset_dummies_pos(self):
        self.dummies_pos = list(range(BUCKET_SIZE))

    def get_block_offset(self, block_idx,dummy_offset):
        if block_idx in self.real_pos.keys():
            offset_real_block = self.real_pos.pop(block_idx)
            return offset_real_block
        else:
            offset_dummy_block = dummy_offset
            self.dummies_pos.remove(offset_dummy_block)
            return offset_dummy_block

    def insert_block(self, block,offset):
        self.dummies_pos.remove(offset)
        self.real_pos[block.block_id] = offset
        self.blocks[offset] = block
        self.current_real_blocks += 1

    """
    method that reads only one block from bucket with given offset
    if block isn't store in bucket , it returns a random dummy   
    """

    def get_block(self, offset):
        block_of_interest = self.blocks[offset]
        self.blocks[offset].invalidate()
        self.count += 1
        return block_of_interest

    def insert_dummy(self, offset):
        self.blocks[offset] = Block(-1, 0)

    def overwrite_block(self,block):
        # assert(isinstance(block,Block))
        for block_id_to_overwrite in self.real_pos.keys():
            if block.block_id == block_id_to_overwrite:
                self.blocks[self.real_pos[block_id_to_overwrite]] = block
                break



'''
    # function that read sequentially a random valid dummy ,starting from a random position
    def get_random_dummy(self):
        starting_pos = randint(0, BUCKET_SIZE - 1)

        while not self.blocks[starting_pos].is_valid():
            starting_pos += 1 % BUCKET_SIZE

        self.blocks[starting_pos].invalidate()
        return self.blocks[starting_pos]

    # function that search for a real block by its block_id if not found,it returns a random selected dummy block
    def get_block(self, block_id):
        self.read_time += 1
        if self.current_real_block == 0:
            return self.get_random_dummy()

        block_to_return = [block for block in self.blocks if block.id == block_id]
        if not block_to_return:
            return self.get_random_dummy()
        else:
            block_to_return[0].invalidate()
            return block_to_return[0]
'''
