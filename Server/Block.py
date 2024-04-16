"""
Class that represent a slot inside a bucket,block can contain dummy data or real data
"""


class Block:
    """
    main constructor ,block_index refers to block index inside each bucket and
    validity (true or false) refers about a block that has been read,true if not
    """

    def __init__(self, data_to_store, block_index):
        # assert(len(data_to_store) <= BLOCK_DATA_LENGTH)
        self.validity = True
        self.data = data_to_store
        self.block_index = block_index

    def __str__(self):
        return f'[BLOCK {self.block_index} INFO]  data:{self.data},is_valid:{self.validity}'

    def set_block_index(self, block_index):
        # assert(block_index<BUCKET_SIZE)
        self.block_index = block_index

    def set_new_data(self, data):
        # assert(len(data<=BLOCK_DATA_LENGTH))
        self.data = data

    def invalidate(self):
        self.validity = False

    def validate(self):
        self.validity = True

    def is_valid(self):
        return self.validity


block = Block(1, 1)
print(block)
