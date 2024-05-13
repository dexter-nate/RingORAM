from Client.ClientStorage import ClientStorage
from Server.ServerStorage import ServerStorage
from Utils import *
from CustomRandom import *

"""
class that declare the interaction between CLient/Server storage and implements the access method   
"""


class RingBridge:

    def __init__(self):
        self.round = 0
        self.randomness = CustomRandom()
        self.client_storage = ClientStorage(self.randomness)
        self.server_storage = ServerStorage(self.randomness)
        print(f'[ORAM INFO]\t')
        print(f'\tREAL-BLOCKS NUM:{REAL_BLOCKS_NUMBER}')
        print(f'\tSLOTS NUM:{SLOTS_NUMBER}')
        print(f'\tTREE HEIGHT:{TREE_HEIGHT}')
        print(f'\tBUCKETS NUM:{BUCKETS_NUMBER}')
        print(f'\tBUCKET SIZE:{BUCKET_SIZE}')
        print(f'\tMAX RB BUCKET:{MAX_REAL_BLOCKS}')
        print(f'\tRESERVED DB BUCKET:{MAX_DUMMY_BLOCKS}')
        print(f'\tLEAVES NUM:{LEAVES_NUMBER}')
        print(f'\tSTARTING LEAF:{LEAVES_OFFSET}')

    """
    method that setup the initial state of both ORAM Tree and Client position map
    """

    def set_initial_state(self):
        print(f'[ORAM INFO]\tinitializing storages')
        self.client_storage.client_hello()
        client_state = self.server_storage.server_hello()
        self.client_storage.init_posmap(client_state)
        print(f'[ORAM INFO]\tclient and server succesfully connected')

    def access(self, op, block_id, data=None):
        if op == 'W' and data is None:
            print(f'[ORAM ERROR] please supply data when write operation is supplied')
            exit(1)

        print(f'[ORAM INFO]\tTRY ACCESS BLOCK {block_id} - OPERATION {op}')

        # fetch then substitute the path of block of interest with a random path
        node = self.client_storage.get_path(block_id)
        new_rand_path = self.randomness.get_random_leaf()
        self.client_storage.update_path(block_id, new_rand_path)

        # try to find along the node path block of interest otherwise return None,
        # bc block must reside in stash
        block,bucket_of_residence = self.server_storage.read_path(node, block_id)

        was_in_stash = False
        if block is None:
            block = self.client_storage.search_in_stash(block_id)
            was_in_stash = True

        if op == 'R' and not was_in_stash:
            print(f'[ORAM INFO]\tsent block {block.block_id} to Client')
        # write
        else:
            block.set_new_data(data)
            if not was_in_stash:
                self.server_storage.update_block(block,bucket_of_residence)
            # self.clientstorage.update_block(block)


            # ????
            # update that block inside the server storage

        self.client_storage.update_stash(block)
        self.round = (self.round + 1) % EVICT_RATE

        if self.round == 0:
            self.evict_path()

        self.early_reshuffle(node)

    def early_reshuffle(self, leaf):
        path = generate_path(leaf)
        for bucket_index in reversed(path):
            bucket = self.server_storage.get_bucket_by_index(bucket_index)
            if bucket.count >= MAX_DUMMY_BLOCKS:
                print(f'[ORAM INFO]\tstarting early reshuffle in bucket {bucket_index}')
                self.read_bucket(bucket_index)
                self.write_bucket(bucket_index)
                bucket.count = 0

    def read_bucket(self, bucket_id):
        z = 0
        bucket = self.server_storage.get_bucket_by_index(bucket_id)
        real_block_indexes = self.server_storage.get_real_indexes(bucket)

        # read all remaining real block
        for block_id in real_block_indexes:
            z += 1
            # this function can be wrapped in server storage
            dummy_offset = self.randomness.get_random_index(bucket.dummies_pos,element=True)
            real_block_offset = bucket.get_block_offset(block_id,dummy_offset)
            block = bucket.get_block(real_block_offset)
            # update the read block with a dummy
            self.server_storage.update_bucket_with_dummy(bucket_id, real_block_offset)
            self.client_storage.update_stash(block)
            print(f'[ORAM INFO]\tREAD REAL BLOCK {block} & INSERT IT INTO STASH')

        for j in range(z, MAX_REAL_BLOCKS):
            dummy_offset = self.randomness.get_random_index(bucket.dummies_pos,element=True)
            dummy_block_offset = bucket.get_block_offset(j,dummy_offset)
            block = bucket.blocks[dummy_block_offset]
            print(f'[ORAM INFO]\tREAD DUMMY BLOCK {block}')

    def write_bucket(self, bucket_index):
        # method can be wrapped in server storage
        self.server_storage.oram_tree[bucket_index].reset_dummies_pos()
        self.server_storage.oram_tree[bucket_index].validate_all()

        for _ in range(MAX_REAL_BLOCKS):
            if self.client_storage.stash:
                block = self.client_storage.get_random_block_from_stash()
                dummies = self.server_storage.get_dummy_indexes(bucket_index)
                random_offset = self.randomness.get_random_index(dummies, element=True)
                self.server_storage.substitute_dummy(bucket_index, random_offset, block)
                print(f'[ORAM INFO]\tsaved from stash block n {block.block_id}'
                      f'to bucket {bucket_index} in position {random_offset}')

            else:
                raise ValueError(f'[ERROR] stash is ambiguously empty')

    def evict_path(self):
        self.server_storage.evict_increment()
        leaf_id = self.server_storage.evict_list[self.server_storage.index_evict_list]
        path = generate_path(leaf_id)
        print(f'[ORAM INFO]\tstart evict to path {path}')
        # print(f"\nLEAF ID: {leaf_id} -- G = {leaf_id} -- EVICT PATH: {list(reversed(path))} --> {path}")
        for bucket_id in reversed(path):
            self.read_bucket(bucket_id)
        for bucket_id in path:
            self.write_bucket(bucket_id)
            self.server_storage.reset_count(bucket_id)


r = RingBridge()
r.set_initial_state()
r.access('R', 0, None)

