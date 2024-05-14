import random

from Client.ClientStorage import ClientStorage
from Server.ServerStorage import ServerStorage, Block
from Utils import *
from CustomRandom import *

"""
class that declare the interaction between Client/Server storage and implements the access method   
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

        # syntax & semantic checks
        if op == 'W' and data is None:
            print(f'[ORAM ERROR] please supply data when write operation is supplied')
            exit(1)
        elif op == 'R' and data is not None:
            print(f"[ORAM ERROR] can't supply data when read")
            exit(1)

        print(f'[ORAM INFO]\tTRY ACCESS BLOCK {block_id} - OPERATION {op}')

        # fetch then substitute the path of block of interest with a random path
        real_node = self.client_storage.get_path(block_id)
        new_rand_path = self.randomness.get_random_leaf()

        self.client_storage.update_path(block_id, new_rand_path)

        # try to find along the real_node path block of interest otherwise return None,
        # bc block must reside in stash
        block = self.server_storage.read_path(real_node, block_id)

        if block is None:
            block = self.client_storage.search_in_stash(block_id)

        if op == 'R':
            print(f'[ORAM INFO]\tsent block {block.block_id} to Client')

        else:  # write
            block.set_new_data(data)
            # if not was_in_stash:
            # self.server_storage.update_block(block, bucket_of_residence)
            # self.clientstorage.update_block(block)

        # crafting block to insert in stash,already valid
        stash_block = Block(block_id, block.data)
        self.client_storage.update_stash(stash_block)

        self.round = (self.round + 1) % EVICT_RATE
        if self.round == 0:
            self.evict_path()

        self.early_reshuffle(real_node)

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
            dummy_offset = self.randomness.get_random(bucket.dummies_pos, element=True)
            real_block_offset = bucket.get_block_offset(block_id, dummy_offset)
            block = bucket.get_block(real_block_offset)

            bucket.current_real_blocks -= 1

            # update the read block with a dummy and insert into stash
            self.server_storage.update_bucket_with_dummy(bucket_id, real_block_offset)
            block.validate()
            self.client_storage.update_stash(block)

            print(f'[ORAM INFO]\tREAD REAL BLOCK {block} & INSERT IT INTO STASH')

        for j in range(z, MAX_REAL_BLOCKS):
            dummy_offset = self.randomness.get_random(bucket.dummies_pos, element=True)
            dummy_block_offset = bucket.get_block_offset(j, dummy_offset)
            block = bucket.blocks[dummy_block_offset]
            print(f'[ORAM INFO]\tREAD DUMMY BLOCK {block}')

    def write_bucket(self, bucket_index):
        # method can be wrapped in server storage
        bucket = self.server_storage.get_bucket_by_index(bucket_index)
        bucket.reset_dummies_pos()
        bucket.validate_all()

        for _ in range(MAX_REAL_BLOCKS):
            if self.client_storage.stash:

                # get random block from stash and update client position map
                block = self.client_storage.get_random_block_from_stash()
                self.client_storage.update_path(block.block_id, bucket_index)

                # then save to oram tree instead of random dummy
                dummies = self.server_storage.get_dummy_indexes(bucket_index)
                random_offset = self.randomness.get_random(dummies, element=True)
                self.server_storage.substitute_dummy(bucket_index, random_offset, block)

                print(f'[ORAM INFO]\tsaved from stash block n {block.block_id}'
                      f'to bucket {bucket_index} in position {random_offset}')
            else:
                break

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

for i in range(63):
    l = random.randint(0, 1)
    if l == 0:
        r.access('R', i)
    else:
        k = random.randint(0, 1)
        if k == 0:
            r.access('W', i, 'vaffanculo caccia')
        else :
            r.access('W', i, 'vaffanculo trombetta')

print('AAAAAAAAAAAA'*10000)
print(r.client_storage)


'''
r.access('R', 0)
print(r.server_storage)
print(r.client_storage)
print('-'*2000)
r.access('R', 0)
print(r.server_storage)
print(r.client_storage)
print('-'*2000)
r.access('R', 0)
print(r.server_storage)
print(r.client_storage)

data in block 0 are not the same in stash & bucket
r.access('R', 0)
r.access('W',0,'new_data')
r.access('R',2)

print(r.server_storage)
print(r.client_storage)
r.access('R',1)

print(r.server_storage)
print(r.client_storage)
'''