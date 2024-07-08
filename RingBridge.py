from Config import *
from Utils import *
from Server import ServerStorage
from Client import ClientStorage
from Randomness.CustomRandom import *

randomness = CustomRandom()


class RingBridge:
    def __init__(self):
        print(f'[*] ORAM INFO: INITIALIZATION\nTREE HEIGHT:{TREE_HEIGHT} -- LB LEAVES:{LEAVES_OFFSET} -- # LEAVES:{LEAVES_NUMBER} --  # RB:{REAL_BLOCKS_NUMBER} -- # SLOTS:{SLOTS_NUMBER} -- # BUCKETS:{BUCKETS_NUMBER} -- MAX RB BUCKET:{MAX_REAL_BLOCKS} -- RES DB BUCKET:{RES_DUMMY_BLOCKS}')
        self.stash = ClientStorage.Stash()
        self.position_map = ClientStorage.PositionMap()
        # Assign for each real block a random leaf
        self.init_position_map()
        ClientStorage.hello()

        # Star inserting all dummies
        self.buckets = [ServerStorage.Bucket(randomness) for _ in range(BUCKETS_NUMBER)]
        # Push the real block into the oram tree
        self.init_buckets()
        ServerStorage.hello()

        self.round = 0
        self.index_evict_list = -1
        self.evict_list = generate_evict_list(LEAVES_OFFSET, BUCKETS_NUMBER)

    def init_position_map(self):
        for i in range(REAL_BLOCKS_NUMBER):
            rand_path = randomness.get_rand()
            self.position_map.set_position(i, rand_path)

    def init_buckets(self):
        for block_idx, rand_path in self.position_map.map.items():
            leaf_id = rand_path
            path = generate_path(leaf_id)
            block = ServerStorage.Block(block_idx, block_idx, True, rand_path)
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
        current_rand_path = self.position_map.get_position(block_idx)
        self.position_map.set_position(block_idx, new_rand_path)

        block = self.read_path(current_rand_path, block_idx)

        found_in_stash = False
        if block.idx == -1:
            found_in_stash = True
            block = self.stash.search_block(block_idx)

        if operation == 'R':
            # print(f"R BLOCK [ID: {block.idx} -- DATA: {block.data}] --> CLIENT")
            pass
        else:
            # print(f"W BLOCK [ID: {block.idx} -- DATA: {new_data}] --> CLIENT (OLD DATA: {block.data})")
            block.set_data(new_data)

        if found_in_stash:
            print(f"[*] ORAM INFO: ACCESS BLOCK [ID: {block.idx} | DATA: {block.data}] -- OPERATION {operation} -- CURRENT READ PATH: {current_rand_path} -- NEW PATH: {new_rand_path} - (S)")
        else:
            print(f"[*] ORAM INFO: ACCESS BLOCK [ID: {block.idx} | DATA: {block.data}] -- OPERATION {operation} -- CURRENT READ PATH: {current_rand_path} -- NEW PATH: {new_rand_path} - (T)")

        stash_block = ServerStorage.Block(block_idx, block.data, True, new_rand_path)
        self.stash.add_block(stash_block)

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
                bucket.blocks[block_offset] = ServerStorage.Block(-1, 0, False, -1)
                bucket.current_real_blocks -= 1
                res = block
            block.invalidate()
            bucket.count += 1
        if res is not None:
            return res
        return block

    def evict_path(self):
        self.index_evict_list = (self.index_evict_list + 1) % len(self.evict_list)
        leaf_id = self.evict_list[self.index_evict_list]

        path = generate_path(leaf_id)
        print(f"[*] ORAM INFO: EVICT PATH -- LEAF ID (G): {leaf_id} -- PATH: {list(reversed(path))} --> {path}")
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
            self.stash.add_block(block)
            bucket.blocks[offset_real_block] = ServerStorage.Block(-1, 0, True, -1)  # substitute real with dummy
            print(f"[*] ORAM INFO: R BUCKET {bucket_idx} -- R REAL BLOCK [ID: {block.idx} | DATA: {block.data}] --> STASH")

        for j in range(z, MAX_REAL_BLOCKS):
            offset_dummy_block = bucket.get_block_offset(j)
            block = bucket.blocks[offset_dummy_block]
            # print(f"[*] ORAM INFO: R BUCKET {bucket_idx} -- READ DUMMY BLOCK {block}")
        print(f"[*] ORAM INFO: R BUCKET {bucket_idx} -- R {MAX_REAL_BLOCKS - z} DUMMY BLOCKS")

    def write_bucket(self, bucket_idx, current_path):
        bucket = self.buckets[bucket_idx]
        bucket.reset_dummies_pos()
        bucket.valid_all_block()
        for _ in range(MAX_REAL_BLOCKS):
            if self.stash.stash:
                rand_pos = randomness.get_rand(self.stash.stash)
                block = self.stash.stash.pop(rand_pos)
                block.set_path(current_path)
                self.position_map.set_position(block.idx, current_path)
                rand_offset = randomness.get_rand(bucket.dummies_pos, element=True)
                bucket.dummies_pos.remove(rand_offset)
                bucket.real_pos[block.idx] = rand_offset
                bucket.blocks[rand_offset] = block
                bucket.current_real_blocks += 1
                print(f"[*] ORAM INFO: W BUCKET {bucket_idx} -- W BLOCK [ID: {block.idx} | DATA: {block.data}]")
            else:
                break  # if stash is empty

    def early_reshuffle(self, leaf_index):
        path = generate_path(leaf_index)
        for bucket_index in reversed(path):
            bucket = self.buckets[bucket_index]
            if bucket.count >= RES_DUMMY_BLOCKS:
                print(f"[*] ORAM INFO: RESHUFFLE BUCKET {bucket_index}")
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
        if len(self.stash.stash) == 0:
            print("!Empty Stash!")
        else:
            print("Stash:")
            for block in self.stash.stash:
                print("  ", block)


ring = RingBridge()
for _ in range(3):
    ring.access(1, 'R', None)
    print('#' * 150)
