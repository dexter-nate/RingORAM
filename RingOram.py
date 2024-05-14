from Config import *
from CustomRandom import *
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad
from Crypto.Util.number import long_to_bytes, bytes_to_long
import os

randomness = CustomRandom()

BLOCK_SIZE = 16
KEY = os.urandom(16)
IV = os.urandom(16)


def encrypt(plaintext):
    plaintext = long_to_bytes(plaintext)
    cipher = AES.new(KEY, AES.MODE_CBC, iv=IV)
    return cipher.encrypt(pad(plaintext, BLOCK_SIZE))


def decrypt(ciphertext):
    cipher = AES.new(KEY, AES.MODE_CBC, iv=IV)
    return bytes_to_long(unpad(cipher.decrypt(ciphertext), BLOCK_SIZE))


def generate_path(leaf_id):
    path = [leaf_id]
    while leaf_id > 0:
        leaf_id = math.ceil(leaf_id / 2) - 1
        path.append(leaf_id)
    return path


def generate_evict_list(leaf_lb, leaf_ub):
    tmp = list(range(leaf_lb, leaf_ub))
    midpoint = len(tmp) // 2
    first_half, second_half = tmp[:midpoint], tmp[midpoint:]
    evict_list = []
    for leaf1, leaf2 in zip(first_half, second_half):
        evict_list.append(leaf1)
        evict_list.append(leaf2)
    return evict_list


class RingORAM:

    class Bucket:
        def __init__(self):
            self.count = 0
            self.current_real_blocks = 0
            self.dummies_pos = list(range(BUCKET_SIZE))
            self.real_pos = {}
            enc_data = encrypt(0)
            self.blocks = [RingORAM.Block(-1, enc_data, True, -1) for _ in range(BUCKET_SIZE)]

        def get_block_offset(self, block_idx):
            if block_idx in self.real_pos.keys():
                offset_real_block = self.real_pos.pop(block_idx)
                return offset_real_block
            else:
                offset_dummy_block = randomness.get_random(self.dummies_pos, element=True)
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
        print(f'   REAL-BLOCKS NUM:{REAL_BLOCKS_NUMBER}')
        print(f'         SLOTS NUM:{SLOTS_NUMBER}')
        print(f'       TREE HEIGHT:{TREE_HEIGHT}')
        print(f'       BUCKETS NUM:{BUCKETS_NUMBER}')
        print(f'       BUCKET SIZE:{BUCKET_SIZE}')
        print(f'     MAX RB BUCKET:{MAX_REAL_BLOCKS}')
        print(f'RESERVED DB BUCKET:{MAX_DUMMY_BLOCKS}')
        print(f'        LEAVES NUM:{LEAVES_NUMBER}')
        print(f'         LB LEAVES:{LEAVES_OFFSET}')
        self.stash = []
        self.position_map = {}

        # Star inserting all dummies
        self.buckets = [RingORAM.Bucket() for _ in range(BUCKETS_NUMBER)]

        # Assign for each real block a random leaf
        self.init_position_map()

        # Push the real block into the oram tree
        self.init_buckets()
        self.round = 0
        self.index_evict_list = -1
        self.evict_list = generate_evict_list(LEAVES_OFFSET, BUCKETS_NUMBER)
        # print("EVICT LIST:", self.evict_list)

    def init_position_map(self):
        for i in range(REAL_BLOCKS_NUMBER):
            rand_path = randomness.get_random_leaf()
            self.position_map[i] = rand_path

    def init_buckets(self):
        for block_idx, rand_path in self.position_map.items():
            leaf_id = rand_path
            path = generate_path(leaf_id)
            block = RingORAM.Block(block_idx, block_idx, True, rand_path)
            enc_data = encrypt(block.data)
            block.set_data(enc_data)
            for bucket_idx in path:
                bucket = self.buckets[bucket_idx]
                if bucket.current_real_blocks < MAX_REAL_BLOCKS:
                    rand_offset = randomness.get_random(bucket.dummies_pos, element=True)
                    bucket.dummies_pos.remove(rand_offset)
                    bucket.real_pos[block_idx] = rand_offset
                    bucket.blocks[rand_offset] = block
                    bucket.current_real_blocks += 1
                    break

    def access(self, block_idx, operation, new_data):
        print(f"TRY ACCESS BLOCK {block_idx} - OPERATION {operation} -- NEW_DATA = {new_data} ↧")
        new_rand_path = randomness.get_random_leaf()
        current_rand_path = self.position_map[block_idx]
        self.position_map[block_idx] = new_rand_path

        block = self.read_path(current_rand_path, block_idx)

        if block.idx == -1:
            block = self.search_in_stash(block_idx)

        if operation == 'R':
            dec_data = decrypt(block.data)
            print(f"Send Data Block {dec_data} to Client")
        # Write
        else:
            new_enc_data = encrypt(new_data)
            block.set_data(new_enc_data)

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
                enc_data = encrypt(0)
                bucket.blocks[block_offset] = RingORAM.Block(-1, enc_data, False, -1)
                bucket.current_real_blocks-=1
                res = block
            block.invalidate()
            bucket.count += 1
        if res is not None:
            return res
        return block

    def search_in_stash(self, block_idx):
        print(f"SEARCH BLOCK {block_idx} IN STASH", end=" --> ")
        for block in self.stash:
            if block.idx == block_idx:
                print(f"FOUND BLOCK {block_idx} IN STASH")
                self.stash.remove(block)
                return block
        return None  # it shouldn't happen

    def evict_path(self):
        self.index_evict_list = self.index_evict_list + 1 % len(self.evict_list)
        leaf_id = self.evict_list[self.index_evict_list]

        path = generate_path(leaf_id)
        print(f"\nLEAF ID: {leaf_id} -- G = {leaf_id} -- EVICT PATH: {list(reversed(path))} --> {path}")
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
            enc_data = encrypt(0)
            bucket.blocks[offset_real_block] = RingORAM.Block(-1, enc_data, True, -1)  # substitute real with dummy
            print(f"READ REAL BLOCK {block} & INSERT IT INTO STASH")

        for j in range(z, MAX_REAL_BLOCKS):
            offset_dummy_block = bucket.get_block_offset(j)
            block = bucket.blocks[offset_dummy_block]
            print(f"READ DUMMY BLOCK {block}")

    def write_bucket(self, bucket_idx, current_path):
        bucket = self.buckets[bucket_idx]
        bucket.reset_dummies_pos()
        bucket.valid_all_block()
        for _ in range(MAX_REAL_BLOCKS):
            if self.stash:
                rand_pos = randomness.get_random(self.stash)
                block = self.stash.pop(rand_pos)
                block.set_path(current_path)
                self.position_map[block.idx] = bucket_idx
                rand_offset = randomness.get_random(bucket.dummies_pos, element=True)
                bucket.dummies_pos.remove(rand_offset)
                bucket.real_pos[block.idx] = rand_offset
                bucket.blocks[rand_offset] = block
                bucket.current_real_blocks += 1
                print(f"WRITE BLOCK {block} INTO BUCKET {bucket_idx}")
            else:
                break  # if stash is empty

    def early_reshuffle(self, leaf_index):
        path = generate_path(leaf_index)
        for bucket_index in reversed(path):
            bucket = self.buckets[bucket_index]
            if bucket.count >= MAX_DUMMY_BLOCKS:
                print(f"\nRESHUFFLE BUCKET {bucket_index}")
                print(f"--> BEFORE: {bucket}")
                self.read_bucket(bucket_index)
                self.write_bucket(bucket_index, leaf_index)
                bucket.count = 0
                print(f"--> AFTER: {bucket}")

    def print_state(self):
        print("\nPosition Map:", self.position_map)
        print("Buckets:")
        for i, bucket in enumerate(self.buckets):
            print("Bucket", i, ":")
            print("  Current Real Blocks:",bucket.current_real_blocks)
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


# TEST ALL
ring.print_state()
for _ in range(63):
    ring.access(1, 'R', None)
    print('A'*11111)

ring.print_state()
print(ring.position_map)
for i in ring.position_map.values():
    if i < 512:
        print(i)

# TEST READ BLOCK 0
"""
# TEST READ
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.print_state()
"""

""""
# TEST READ & WRITE BUCKET 2
ring.print_state()
ring.read_bucket(2)
ring.print_state()
ring.write_bucket(2)
ring.print_state()
"""

"""
# TEST RESHUFFLE BUCKET 0
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.access(1, 'R', new_data=None)
ring.access(2, 'R', new_data=None)
ring.access(0, 'R', new_data=None)
"""

"""
# TEST EVICT PATH
ring.print_state()
ring.evict_path()
ring.evict_path()
ring.print_state()
"""
