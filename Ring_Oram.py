from Config import *
from random import randint, choice


def generate_path(leaf_id):
    path = [leaf_id]
    while leaf_id > 0:
        leaf_id = math.ceil(leaf_id / 2) - 1
        path.append(leaf_id)
    return path


class RingORAM:
    class Bucket:
        def __init__(self):
            self.blocks = [None] * BUCKET_SIZE
            self.bucket_position_map = {}
            self.current_real_block = 0
            self.count = 0

        def __str__(self):
            data_list = [(block.data, block.valid, block.block_index) for block in self.blocks]
            return str(data_list) + f' -- # READS: {self.count}'

    class Block:
        def __init__(self, data, block_index):
            self.valid = True
            self.data = data
            self.block_index = block_index

        def set_block_index(self, block_index):
            self.block_index = block_index

        def set_new_value(self, data):
            self.data = data

        def invalidate(self):
            self.valid = False

        def validate(self):
            self.valid = True

        def __str__(self):
            return f'data={self.data}, is_valid={self.valid}, block_index={self.block_index}'

    def __init__(self):
        print(f'REAL-BLOCKS NUM:{REAL_BLOCKS_NUMBER}')
        print(f'      SLOTS NUM:{SLOTS_NUMBER}')
        print(f'    TREE HEIGHT:{TREE_HEIGHT}')
        print(f'    BUCKETS NUM:{BUCKETS_NUMBER}')
        print(f'    BUCKET SIZE:{BUCKET_SIZE}')
        print(f'  MAX RB BUCKET:{MAX_REAL_BLOCKS}')
        print(f'  MAX DB BUCKET:{MAX_DUMMY_BLOCKS}')
        print(f'     LEAVES NUM:{LEAVES_NUMBER}')
        print(f'      LB LEAVES:{LEAVES_OFFSET}')
        self.stash = []
        self.position_map = {}

        # Star inserting all dummies
        self.buckets = [RingORAM.Bucket() for _ in range(BUCKETS_NUMBER)]
        for i in range(BUCKETS_NUMBER):
            for j in range(BUCKET_SIZE):
                data = RingORAM.Block('dummy_block', j)
                self.buckets[i].blocks[j] = data

        # Assign for each real block a random leaf
        self.init_position_map()

        # Push the real block into the oram tree
        self.init_buckets()
        self.round = 0

    def init_position_map(self):
        for i in range(REAL_BLOCKS_NUMBER):
            random_path = randint(LEAVES_OFFSET, BUCKETS_NUMBER - 1)
            self.position_map[i] = random_path

    def init_buckets(self):
        for block_id, random_path in self.position_map.items():
            leaf_id = random_path
            real_path = generate_path(leaf_id)
            data = RingORAM.Block(f'block_idx:{block_id}', -1)
            block_index = randint(0, BUCKET_SIZE - 1)
            data.set_block_index(block_index)
            inserted = False
            for bucket_index in real_path:
                # Check if bucket can store real block and if yes it checks to overwrite only dummy block
                if (
                        self.buckets[bucket_index].current_real_block < MAX_REAL_BLOCKS
                        and self.buckets[bucket_index].blocks[block_index].data == 'dummy_block'
                ):
                    self.buckets[bucket_index].blocks[block_index] = data
                    self.buckets[bucket_index].bucket_position_map[block_id] = block_index
                    self.buckets[bucket_index].current_real_block += 1
                    inserted = True
                    break
            if not inserted:
                print('Error - No Buckets Free')

    def access(self, block_id, operation, new_data):
        print(f"TRY ACCESS BLOCK {block_id} - OPERATION {operation} -- NEW_DATA = {new_data}")
        # New_random_path should be chosen between(0,2**TREE_HEIGHT-1)
        new_random_path = randint(LEAVES_OFFSET, BUCKETS_NUMBER - 1)
        current_bucket_index = self.position_map[block_id]
        self.position_map[block_id] = new_random_path

        data = self.read_path(current_bucket_index, block_id)
        if data is None:
            print("Block not found in Buckets. Searching in Stash...")
            data = self.search_in_stash(block_id)
        if operation == 'W':
            data.set_new_value(new_data)

        if data is not None and data not in self.stash:
            self.stash.append(data)

        self.round = (self.round + 1) % EVICT_RATE
        if self.round == 0:
            evict_path()

        self.early_reshuffle(current_bucket_index)

    def read_path(self, current_bucket_index, block_id):
        data = None
        path = generate_path(current_bucket_index)
        for bucket_index in path:
            available_positions = [p for p in range(BUCKET_SIZE) if p not in self.buckets[bucket_index].bucket_position_map.values()]
            random_pos = choice(available_positions)
            self.buckets[bucket_index].count += 1
            try:
                block_index = self.buckets[bucket_index].bucket_position_map[block_id]
                if self.buckets[bucket_index].blocks[block_index].valid:
                    self.buckets[bucket_index].blocks[block_index].invalidate()
                    data = self.buckets[bucket_index].blocks[block_index]
                    print(data)
                else:
                    data = self.buckets[bucket_index].bucket_position_map[0.1]
            except KeyError:
                random_pos = self.get_rand_dummy(bucket_index, random_pos, available_positions)
                self.buckets[bucket_index].blocks[random_pos].invalidate()
                expected_dummy = self.buckets[bucket_index].blocks[random_pos]
                print(expected_dummy)
        return data

    def get_rand_dummy(self, bucket_index, random_pos, available_positions):
        while not self.buckets[bucket_index].blocks[random_pos].valid:
            random_pos = choice(available_positions)
        return random_pos

    def search_in_stash(self, block_id):
        for block in self.stash:
            if block.data == f'block_idx:{block_id}':
                return block
        return None

    def evict_path(self):
        """
        Not implemented yet
        """

    def early_reshuffle(self, bucket_index):
        path = generate_path(bucket_index)
        # READ BUCKET
        for bucket_id in path:
            available_positions = [p for p in range(BUCKET_SIZE) if p not in self.buckets[bucket_index].bucket_position_map.values()]
            random_pos = choice(available_positions)
            bucket = self.buckets[bucket_id]
            if bucket.count >= MAX_DUMMY_BLOCKS:
                print(f"RESHUFFLE BUCKET {bucket_id}")
                for z in range(MAX_REAL_BLOCKS):
                    if bucket.current_real_block > 0:
                        for k in bucket.bucket_position_map.values():
                            block = bucket.blocks[k]
                            if block.valid:
                                z += 1
                                bucket.current_real_block -= 1
                                self.stash.append(block)
                    else:
                        self.get_rand_dummy(bucket_id, random_pos, available_positions)

                # WRITE BUCKET
                max_reads = MAX_REAL_BLOCKS
                for i in range(len(self.stash)):
                    block = self.stash.pop(0)
                    inserted = False
                    block.validate()
                    while not inserted:
                        random_pos = choice(available_positions)
                        bucket.blocks[random_pos] = block
                        bucket.bucket_position_map[block.block_index] = random_pos
                        self.position_map[block.block_index] = bucket_index
                        bucket.current_real_block += 1
                        inserted = True
                    max_reads -= 1
                    if max_reads == 0:
                        break
                    bucket.count = 0

    def print_state(self):
        print("Position Map:", self.position_map)
        print("Buckets:")
        for i, bucket in enumerate(self.buckets):
            print("Bucket", i, ":", bucket, end=" -- ")
            print("Current Real Blocks:", bucket.current_real_block)
        if len(self.stash) == 0:
            print("!Empty Stash!", end="")
        else:
            print("Stash:")
            for block in self.stash:
                print(block, end=" | ")


ring = RingORAM()
ring.print_state()
print("\n")
for i in range(MAX_DUMMY_BLOCKS):
    ring.access(5, 'R', new_data=None)
print("\n")
ring.print_state()
