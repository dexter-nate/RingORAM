from Config import *
from random import randint


def generate_path(leaf_id):
    path = [leaf_id]
    while leaf_id > 0:
        leaf_id = math.ceil(leaf_id / 2) - 1
        path.append(leaf_id)
    return path


def choose_leaf_id(lb_leaf_id, bucket_id):
    leaf_id = bucket_id
    if bucket_id < lb_leaf_id:
        while leaf_id < lb_leaf_id:
            child_id = randint(1, 2)
            leaf_id = leaf_id * 2 + child_id
    return leaf_id


class RingORAM:
    class Bucket:
        def __init__(self):
            self.blocks = [None] * BUCKET_SIZE
            self.bucket_position_map = {}
            self.current_real_block = 0

        def __str__(self):
            data_list = [(block.data, block.valid, block.block_index) for block in self.blocks]
            return str(data_list)

    class Block:
        def __init__(self, data, block_index):
            self.valid = True
            self.data = data
            self.block_index = block_index

        def set_block_index(self, block_index):
            self.block_index = block_index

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
        self.position_map = {}
        self.buckets = [RingORAM.Bucket() for _ in range(BUCKETS_NUMBER)]
        for i in range(BUCKETS_NUMBER):
            for j in range(BUCKET_SIZE):
                data = RingORAM.Block('dummy_block', j)
                self.buckets[i].blocks[j] = data
        self.init_position_map()
        self.init_buckets()

    def init_position_map(self):
        for i in range(REAL_BLOCKS_NUMBER):
            random_path = randint(0, LEAVES_NUMBER - 1)
            self.position_map[i] = random_path

    def init_buckets(self):
        for block_id, random_path in self.position_map.items():
            leaf_id = choose_leaf_id(LEAVES_OFFSET, random_path)
            real_path = generate_path(leaf_id)
            data = RingORAM.Block(f'block_idx:{block_id}', -1)
            block_index = randint(0, BUCKET_SIZE - 1)
            data.set_block_index(block_index)
            inserted = False
            for bucket_index in real_path:
                if (
                        self.buckets[bucket_index].current_real_block < MAX_REAL_BLOCKS
                        and self.buckets[bucket_index].blocks[block_index].data == 'dummy_block'
                ):
                    self.buckets[bucket_index].blocks[block_index] = data
                    self.buckets[bucket_index].bucket_position_map[block_index] = data
                    self.buckets[bucket_index].current_real_block += 1
                    inserted = True
                    break
            if not inserted:
                print('Error - No Buckets Free')

    def print_state(self):
        print("Position Map:", self.position_map)
        print("Buckets:")
        for i, bucket in enumerate(self.buckets):
            print("Bucket", i, ":", bucket, end=" -- ")
            print("Current Real Blocks:", bucket.current_real_block)


ring = RingORAM()
ring.print_state()
