from Bucket import *
from Ring_Oram import *

"""
class that represents binary tree using indexes of buckets
"""


class ServerStorage:
    def __init__(self):
        self.oram_tree = [Bucket() for i in range(BUCKETS_NUMBER)]

    def server_hello(self):
        return self.init_tree()
        #return values for client position map


    def init_tree(self):

        client_state = []
        for block_id in REAL_BLOCKS_NUMBER:
            path = generate_path(randint(LEAVES_OFFSET, BUCKETS_NUMBER - 1))
            block_to_insert = Block(block_id,f'{block_id}-th real block')
            try:
                client_state.append(self.insert_in_path(block_to_insert,path))
            except:
                #root full
                ValueError()

        return client_state


    def insert_in_path(self,block,path):
        for node in path:
            if self.oram_tree[node].current_real_blocks < MAX_REAL_BLOCKS:
                self.oram_tree[node].insert_block(block)
                return node

        raise ValueError('ORAM TREE IS FULL')




