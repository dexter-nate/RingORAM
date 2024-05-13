from random import randint

"""
class that represents the stash memory owned by Client,stash can only store real block
"""


class Stash:

    def __init__(self):
        self.stash = []  # list of blocks

    def __str__(self):
        if len(self.stash) == 0:
            return f"[STASH INFO]\tstash is empty"
        else:
            block_str = "\n".join(str(block) for block in self.stash)
            return f"[STASH INFO]\n\t\t\t{block_str}"

    def __len__(self):
        return len(self.stash)

    """
    method that search sequentially the block of interest in the stash,the function is called when the block of interest
    isn't found in oram tree
    """

    def search_block(self, block_id):
        print(f"[STASH INFO]\tSEARCH BLOCK {block_id} IN STASH", end=" --> ")
        for block in self.stash:
            if block_id == block.block_id:
                print(f"FOUND BLOCK {block_id} IN STASH")
                self.remove(block)
                return block

    def add(self, block):
        # assert (isinstance(block, Block))
        self.stash.append(block)

    def remove(self, block):
        # assert (isinstance(block, Block))
        self.stash.remove(block)

    def fetch_block_by_index(self,index):
        return self.stash.pop(index)

    '''
    def get_random_block(self):
        random_pos = randint(0, self.__len__())
        return self.stash.pop(random_pos)
    '''
