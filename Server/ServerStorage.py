from Server.Bucket import *
from Server.Block import *
from Utils import *
from random import randint

"""
class that represents binary tree using indexes of buckets
"""


class ServerStorage:
    def __init__(self):
        self.oram_tree = [Bucket() for _ in range(BUCKETS_NUMBER)]

    def __str__(self):
        # bucket_str = '\n'.join(str(bucket) for bucket in self.oram_tree)
        bucket_str = ''
        for index, bucket in enumerate(self.oram_tree):
            bucket_str += f'BUCKET N.{index}\n{bucket}\n'
        return f'[SERVER INFO START]\n\n{bucket_str}\n[SERVER INFO END]\n'

    def get_bucket_by_index(self, bucket_index):
        return self.oram_tree[bucket_index]

    def server_hello(self):
        return self.init_tree()
        # return values for client position map

    def init_tree(self):

        client_state = []
        for block_id in range(REAL_BLOCKS_NUMBER):
            path = generate_path(randint(LEAVES_OFFSET, BUCKETS_NUMBER - 1))
            block_to_insert = Block(block_id, f'{block_id}-th real block')
            client_state.append(self.insert_in_path(block_to_insert, path))
        return client_state

    def insert_in_path(self, block, path):
        for node in path:
            if self.oram_tree[node].current_real_blocks < MAX_REAL_BLOCKS:
                self.oram_tree[node].insert_block(block)
                return node

        raise ValueError('ORAM TREE IS FULL')

    def read_path(self, node, block_id):
        path = generate_path(node)
        for bucket_index in path:
            bucket = self.oram_tree[bucket_index]
            block_offset = bucket.get_block_offset(block_id)
            block = bucket.get_block(block_offset)
            # TODO fix read_path method if necessary
            if block.block_id > 0 and block.validity:
                return block
            else:
                return None  # block is is stash ,client will read itself

    @staticmethod
    def get_real_indexes(bucket):
        return list(bucket.real_pos.keys())

    def get_dummy_indexes(self, bucker_index):
        return self.oram_tree[bucker_index].dummies_pos

    def update_bucket_with_dummy(self, bucket_id, offset):
        self.oram_tree[bucket_id].insert_dummy(offset)

    def substitute_dummy(self, bucket_index, offset, block):
        bucket = self.oram_tree[bucket_index]
        bucket.dummies_pos.remove(offset)
        bucket.real_pos[block.block_id] = offset
        bucket[offset] = block
        bucket.current_real_blocks += 1
