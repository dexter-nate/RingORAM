from Client.ClientStorage import ClientStorage
from Server.ServerStorage import ServerStorage
from random import randint, choice
from Utils import *
from CustomRandom import *

"""
class that declare the interaction between CLient/Server storage and implements the access method   
"""


class RingBridge:

    def __init__(self):
        self.round = 0
        self.client_storage = ClientStorage()
        self.server_storage = ServerStorage()
        self.set_initial_state()
        self.randomness = CustomRandom()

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
            print(f'[ORAM INFO]\tplease supply data when write operation is supplied')
            exit(1)

        print(f'[ORAM INFO]\tTRY ACCESS BLOCK {block_id} - OPERATION {op}')

        # fetch then substitute the path of block of iterest
        node = ClientStorage.get_path(block_id)
        new_rand_path = randint(LEAVES_OFFSET, BUCKETS_NUMBER - 1)
        ClientStorage.update_path(block_id, new_rand_path)

        block = ServerStorage.read_path(node, block_id)
        if block is None:
            block = self.client_storage.search_in_stash(block_id)

        if op == 'R':
            print(f'[ORAM INFO]\tsent block {block.block_id} to Client')
        else:
            block.set_new_data(data)
            # ????
            # update that block inside the server storage

        ClientStorage.update_stash(block)
        self.round = (self.round + 1) % EVICT_RATE

        # if self.round == 0:
        # evict_path()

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
            real_block_offset = bucket.get_block_offset(block_id)
            block = bucket.get_block(real_block_offset)
            # update the read block with a dummy
            self.server_storage.update_bucket_with_dummy(bucket_id, real_block_offset)
            self.client_storage.update_stash(block)
            print(f'[ORAM INFO]\tREAD REAL BLOCK {block} & INSERT IT INTO STASH')

        for j in range(z, MAX_REAL_BLOCKS):
            dummy_block_offset = bucket.get_block_offset(j)
            block = bucket.blocks[dummy_block_offset]
            print(f'[ORAM INFO]\tREAD DUMMY BLOCK {block}')

    def write_bucket(self, bucket_index):
        bucket = self.server_storage.get_bucket_by_index(bucket_index)
        bucket.reset_dummies_pos()
        bucket.validate_all()

        for _ in range(MAX_REAL_BLOCKS):
            if self.client_storage.stash:
                block = self.client_storage.get_random_block_from_stash()
                random_offset = choice(self.server_storage.get_dummy_indexes(bucket_index))
                self.server_storage.substitute_dummy(bucket_index, random_offset, block)
                print(f'[ORAM INFO]\tsaved from stash block n {block.block_id}'
                      f'to bucket {bucket_index} in position {random_offset}')

            else:
                raise ValueError(f'[ERROR] stash is ambiguously empty')
