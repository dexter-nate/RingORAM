from Config import *
from Randomness.CustomRandom import *
from Utils import *
from Logger import *


randomness = CustomRandom()


class RingORAM:

    class Bucket:
        def __init__(self):
            self.count = 0
            self.current_real_blocks = 0
            self.dummies_pos = list(range(BUCKET_SIZE))
            self.real_pos = {}
            self.blocks = [RingORAM.Block(-1, 0, True, -1) for _ in range(BUCKET_SIZE)]

        def get_block_offset(self, block_idx):
            if block_idx in self.real_pos.keys():
                offset_real_block = self.real_pos.pop(block_idx)
                return offset_real_block
            else:
                offset_dummy_block = randomness.get_rand(self.dummies_pos, element=True)
                self.dummies_pos.remove(offset_dummy_block)
                return offset_dummy_block

        def reset_dummies_pos(self):
            self.dummies_pos = list(range(BUCKET_SIZE))

        def valid_all_block(self):
            for block in self.blocks:
                block.validate()

        def __str__(self):
            block_str = "\n".join(str(block) for block in self.blocks)
            return f"Count: {self.count}, Current Real Blocks: {self.current_real_blocks}, Real Positions: {self.real_pos}, Dummy Positions: {self.dummies_pos}\nBlocks:\n{block_str}"

    class Block:
        def __init__(self, idx, data, valid, path):
            self.idx = idx
            self.data = data
            self.valid = valid
            self.path = path

        def invalidate(self):
            self.valid = False

        def validate(self):
            self.valid = True

        def set_data(self, new_data):
            self.data = new_data

        def set_path(self, new_path):
            self.path = new_path

        def __str__(self):
            return f"Idx: {self.idx}, Data: {self.data}, Valid: {self.valid}, Path: {self.path}"

    def __init__(self):
        self.server_logger = Logger('server.log')
        self.client_logger = Logger('client.log')
        self.server_logger.clear_log()
        self.client_logger.clear_log()

        init_params = f'[*] ORAM INFO: INITIALIZATION --> TREE HEIGHT: {TREE_HEIGHT} -- LB LEAVES: {LEAVES_OFFSET} -- # LEAVES: {LEAVES_NUMBER} --  # RB: {REAL_BLOCKS_NUMBER} -- # SLOTS: {SLOTS_NUMBER} -- # BUCKETS: {BUCKETS_NUMBER} -- MAX RB BUCKET: {MAX_REAL_BLOCKS} -- RES DB BUCKET: {RES_DUMMY_BLOCKS}'
        print(init_params)
        self.server_logger.log_message(init_params)

        self.stash = []
        self.position_map = {}

        # Star inserting all dummies
        self.buckets = [RingORAM.Bucket() for _ in range(BUCKETS_NUMBER)]

        # Assign for each real block a random leaf
        self.init_position_map()
        init_pos_map = '[*] ORAM INFO: INITIALIZATION --> POS MAP: ' + str(self.position_map)
        print(init_pos_map)
        self.client_logger.log_message(init_pos_map)

        # Push the real block into the oram tree
        self.init_buckets()
        self.round = 0
        self.index_evict_list = -1
        self.evict_list = generate_evict_list(LEAVES_OFFSET, BUCKETS_NUMBER)

    def init_position_map(self):
        for i in range(REAL_BLOCKS_NUMBER):
            rand_path = randomness.get_rand()
            self.position_map[i] = rand_path

    def init_buckets(self):
        for block_idx, rand_path in self.position_map.items():
            leaf_id = rand_path
            path = generate_path(leaf_id)
            block = RingORAM.Block(block_idx, block_idx, True, rand_path)
            block.set_data(block.data)
            for bucket_idx in path:
                bucket = self.buckets[bucket_idx]
                if bucket.current_real_blocks < MAX_REAL_BLOCKS:
                    rand_offset = randomness.get_rand(bucket.dummies_pos, element=True)
                    bucket.dummies_pos.remove(rand_offset)
                    bucket.real_pos[block_idx] = rand_offset
                    bucket.blocks[rand_offset] = block
                    bucket.current_real_blocks += 1
                    break

    def access(self, block_idx, operation, new_data):
        new_rand_path = randomness.get_rand()
        current_rand_path = self.position_map[block_idx]
        self.position_map[block_idx] = new_rand_path

        block = self.read_path(current_rand_path, block_idx)

        found_in_stash = False
        if block.idx == -1:
            found_in_stash = True
            block = self.search_in_stash(block_idx)

        if operation == 'R':
            # print(f"R BLOCK [ID: {block.idx} -- DATA: {block.data}] --> CLIENT")
            pass
        else:
            # print(f"W BLOCK [ID: {block.idx} -- DATA: {new_data}] --> CLIENT (OLD DATA: {block.data})")
            block.set_data(new_data)

        if found_in_stash:
            access_info = f"[*] ORAM INFO: ACCESS BLOCK [ID: {block.idx} | DATA: {block.data}] -- OPERATION {operation} -- CURRENT READ PATH: {current_rand_path} -- NEW PATH: {new_rand_path} - (S)"
        else:
            access_info = f"[*] ORAM INFO: ACCESS BLOCK [ID: {block.idx} | DATA: {block.data}] -- OPERATION {operation} -- CURRENT READ PATH: {current_rand_path} -- NEW PATH: {new_rand_path} - (T)"
        print(access_info)
        self.server_logger.log_message(access_info)
        self.client_logger.log_message(access_info)

        stash_block = RingORAM.Block(block_idx, block.data, True, new_rand_path)
        self.stash.append(stash_block)

        self.round = (self.round + 1) % EVICT_RATE
        if self.round == 0:
            self.evict_path()

        self.early_reshuffle(current_rand_path)

    def read_path(self, current_bucket_idx, block_idx):
        res = block = None
        path = generate_path(current_bucket_idx)
        for bucket_idx in path:
            bucket = self.buckets[bucket_idx]
            block_offset = bucket.get_block_offset(block_idx)
            block = bucket.blocks[block_offset]
            if block.idx != -1:
                bucket.blocks[block_offset] = RingORAM.Block(-1, 0, False, -1)
                bucket.current_real_blocks -= 1
                res = block
            block.invalidate()
            bucket.count += 1
        if res is not None:
            return res
        return block

    def search_in_stash(self, block_idx):
        # print(f"SEARCH BLOCK {block_idx} IN STASH", end=" --> ")
        for block in self.stash:
            if block.idx == block_idx:
                # print(f"FOUND")
                self.stash.remove(block)
                return block
            else:
                # print(f"NOT FOUND")
                pass
        return None  # it shouldn't happen

    def evict_path(self):
        self.index_evict_list = (self.index_evict_list + 1) % len(self.evict_list)
        leaf_id = self.evict_list[self.index_evict_list]

        path = generate_path(leaf_id)
        evict_info = f"[*] ORAM INFO: EVICT PATH -- LEAF ID (G): {leaf_id} -- PATH: {list(reversed(path))} --> {path}"
        print(evict_info)
        self.server_logger.log_message(evict_info)

        for bucket_idx in reversed(path):
            self.read_bucket(bucket_idx)
        for bucket_idx in path:
            self.write_bucket(bucket_idx, leaf_id)
            bucket = self.buckets[bucket_idx]
            bucket.count = 0

    def read_bucket(self, bucket_idx):
        z = 0
        bucket = self.buckets[bucket_idx]

        real_pos_copy = list(bucket.real_pos.keys())

        for block_idx in real_pos_copy:
            z += 1
            offset_real_block = bucket.get_block_offset(block_idx)
            block = bucket.blocks[offset_real_block]
            bucket.current_real_blocks -= 1
            self.stash.append(block)
            bucket.blocks[offset_real_block] = RingORAM.Block(-1, 0, True, -1)  # substitute real with dummy
            rb_info = f"[*] ORAM INFO: R BUCKET {bucket_idx} -- R REAL BLOCK [ID: {block.idx} | DATA: {block.data}] --> STASH"
            print(rb_info)
            self.server_logger.log_message(rb_info)

        for j in range(z, MAX_REAL_BLOCKS):
            offset_dummy_block = bucket.get_block_offset(j)
            block = bucket.blocks[offset_dummy_block]
            # print(f"[*] ORAM INFO: R BUCKET {bucket_idx} -- READ DUMMY BLOCK {block}")
        db_info = f"[*] ORAM INFO: R BUCKET {bucket_idx} -- R {MAX_REAL_BLOCKS - z} DUMMY BLOCKS"
        print(db_info)
        self.server_logger.log_message(db_info)

    def write_bucket(self, bucket_idx, current_path):
        bucket = self.buckets[bucket_idx]
        bucket.reset_dummies_pos()
        bucket.valid_all_block()
        for _ in range(MAX_REAL_BLOCKS):
            if self.stash:
                rand_pos = randomness.get_rand(self.stash)
                block = self.stash.pop(rand_pos)
                block.set_path(current_path)
                self.position_map[block.idx] = current_path
                rand_offset = randomness.get_rand(bucket.dummies_pos, element=True)
                bucket.dummies_pos.remove(rand_offset)
                bucket.real_pos[block.idx] = rand_offset
                bucket.blocks[rand_offset] = block
                bucket.current_real_blocks += 1
                writing_info = f"[*] ORAM INFO: W BUCKET {bucket_idx} -- W BLOCK [ID: {block.idx} | DATA: {block.data}]"
                print(writing_info)
                self.server_logger.log_message(writing_info)
            else:
                break  # if stash is empty

    def early_reshuffle(self, leaf_index):
        path = generate_path(leaf_index)
        for bucket_index in reversed(path):
            bucket = self.buckets[bucket_index]
            if bucket.count >= RES_DUMMY_BLOCKS:
                reshuffle_info = f"[*] ORAM INFO: RESHUFFLE BUCKET {bucket_index}"
                print(reshuffle_info)
                self.server_logger.log_message(reshuffle_info)

                # print(f"--> BEFORE: {bucket}")
                self.read_bucket(bucket_index)
                self.write_bucket(bucket_index, leaf_index)
                bucket.count = 0
                # print(f"--> AFTER: {bucket}")

    def print_state(self):
        print("\nPosition Map:", self.position_map)
        print("Buckets:")
        for i, bucket in enumerate(self.buckets):
            print("Bucket", i, ":")
            print("  Current Real Blocks:", bucket.current_real_blocks)
            print("  Count:", bucket.count)
            print("  Real Positions:", bucket.real_pos)
            print("  Dummy Positions:", bucket.dummies_pos)
            print("  Blocks:")
            for block in bucket.blocks:
                print("    ", block)
        if len(self.stash) == 0:
            print("!Empty Stash!")
        else:
            print("Stash:")
            for block in self.stash:
                print("  ", block)


ring = RingORAM()
# ALL OPS
for _ in range(3):
    ring.access(1, 'R', None)
    print('#' * 150)

"""
# READ BLOCK 0
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.print_state()
"""

""""
# READ & WRITE BUCKET 2
ring.print_state()
ring.read_bucket(2)
ring.print_state()
ring.write_bucket(2)
ring.print_state()
"""

"""
# RESHUFFLE BUCKET 0
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.access(1, 'R', new_data=None)
ring.access(2, 'R', new_data=None)
ring.access(0, 'R', new_data=None)
"""

"""
# EVICT PATH
ring.print_state()
ring.evict_path()
ring.evict_path()
ring.print_state()
"""
