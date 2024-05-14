
"""
Class that represent a slot inside a bucket,block can contain dummy data or real data
"""


class Block:
    """
    main constructor ,block_id refers to block identifier between 0 and REAL_BLOCK_NUMBER and
    validity (true or false) refers about a block that has been read,true if not
    """
    # MAYBE POSIBLE REMOVE PATH
    def __init__(self, block_id, data_to_store, validity = True):  # , path):
        # assert (len(data_to_store) <= BLOCK_DATA_LENGTH)
        self.data = data_to_store
        self.block_id = block_id
        self.validity = validity
        # self.path = path

    def __str__(self):
        return f'[BLOCK {self.block_id} INFO]  data:{self.data}; is_valid:{self.validity}'  # ; path:{self.path}'

    def set_new_data(self, data):
        # assert(len(data<=BLOCK_DATA_LENGTH))
        self.data = data

    def invalidate(self):
        self.validity = False

    def validate(self):
        self.validity = True

    def is_valid(self):
        return self.validity

    '''
    def set_path(self, new_path):
        self.path = new_path
    '''