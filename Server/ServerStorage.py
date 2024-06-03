from Server.Bucket import *
from Server.Block import *
from Utils import *
from Randomness.CustomRandom import *


class ServerStorage:

    def __init__(self, randomness):
        self.oram_tree = [Bucket() for _ in range(BUCKETS_NUMBER)]
        self.index_evict_list = -1
        self.evict_list = generate_evict_list(LEAVES_OFFSET, BUCKETS_NUMBER)
        self.randomness = randomness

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
            path = generate_path(self.randomness.get_random_leaf())
            block_to_insert = Block(block_id, f'{block_id}-th real block')
            client_state.append(self.insert_in_path(block_to_insert, path))
        return client_state

    def insert_in_path(self, block, path):
        for node in path:
            if self.oram_tree[node].current_real_blocks < MAX_REAL_BLOCKS:
                rand_offset = self.randomness.get_random(self.oram_tree[node].dummies_pos, element=True)
                self.oram_tree[node].insert_block(block, rand_offset)
                return node

        raise ValueError('ORAM TREE IS FULL')

    def read_path(self, node, block_id):
        path = generate_path(node)
        res = None

        for bucket_index in path:
            bucket = self.oram_tree[bucket_index]

            dummy_offset = self.randomness.get_random(bucket.dummies_pos, element=True)
            block_offset = bucket.get_block_offset(block_id, dummy_offset)
            block = bucket.get_block(block_offset)
            # print(f'[SERVER INFO] block read from bucket {bucket_index}: {block}')

            if block.block_id >= 0: # block of interest is found
                res = block
                bucket.blocks[block_offset] = Block(-1, '0', False)
                bucket.current_real_blocks -= 1

            # updating bucket param in get_block method
            # block.invalidate()
            # bucket.count += 1

        return res

    @staticmethod
    def get_real_indexes(bucket):
        return list(bucket.real_pos.keys())

    def get_dummy_indexes(self, bucket_index):
        return self.oram_tree[bucket_index].dummies_pos

    def update_bucket_with_dummy(self, bucket_id, offset):
        # self.oram_tree[bucket_id].insert_dummy(offset)
        self.oram_tree[bucket_id].blocks[offset] = Block(-1, '0', False)

    def substitute_dummy(self, bucket_index, offset, block):
        bucket = self.oram_tree[bucket_index]
        bucket.dummies_pos.remove(offset)
        bucket.real_pos[block.block_id] = offset
        bucket.blocks[offset] = block
        bucket.current_real_blocks += 1

    def evict_increment(self):
        self.index_evict_list = self.index_evict_list + 1 % len(self.evict_list)

    def update_block(self, block, bucket_id):
        # assert(isinstance(block,Block))
        self.oram_tree[bucket_id].overwrite_block(block)
        print(f'[SERVER INFO] block {block.block_id} successfully write')

    def reset_count(self, bucket_id):
        self.oram_tree[bucket_id].count = 0
