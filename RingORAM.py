import math
import random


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
            child_id = random.randint(1, 2)
            leaf_id = leaf_id * 2 + child_id
    return leaf_id


class RingORAM:
    def __init__(self, num_blocks, bucket_size):
        self.num_blocks = num_blocks
        self.bucket_size = bucket_size
        self.tree_height = math.ceil(math.log2(num_blocks)) - 1
        self.num_tree_blocks = pow(2, self.tree_height + 1) - 1
        self.lb_leaf_id = pow(2, self.tree_height) - 1
        self.stash = []
        self.position_map = {}
        self.buckets = [[0, 0, 0] for _ in range(self.num_tree_blocks)]
        self.num_real_blocks = [0 for _ in range(self.num_tree_blocks)]
        self.max_capacity_bucket = math.floor(size_bucket * 0.4)  # 40% di bucket_size [40% reals - 60% dummies]

        self.initialize_position_map()
        self.initialize_buckets()

    def initialize_position_map(self):
        possible_positions = list(range(self.num_tree_blocks))
        for i in range(1, self.num_blocks + 1):
            found = False
            while not found:
                pos = random.choice(possible_positions)
                if self.num_real_blocks[pos] < self.max_capacity_bucket:
                    found = True
                    self.position_map[i] = pos
                    self.num_real_blocks[pos] += 1
                else:
                    possible_positions.remove(pos)
        print(self.num_real_blocks)

    def initialize_buckets(self):
        for block_id, bucket_id in self.position_map.items():
            while True:
                pos_block = random.randint(0, 2)
                if self.buckets[bucket_id][pos_block] == 0:
                    self.buckets[bucket_id][pos_block] = block_id
                    break

    def read_access(self, block_id):
        bucket_id = self.position_map[block_id]
        self.read_path(bucket_id, block_id)
        self.remap_block(block_id)
        # self.evict_path()
        # self.reshuffle()

    def read_path(self, bucket_id, block_id):
        leaf_id = choose_leaf_id(self.lb_leaf_id, bucket_id)
        path = generate_path(leaf_id)
        for idx_bucket in path:
            bucket = self.buckets[idx_bucket]
            if block_id in bucket:
                self.stash.append(block_id)
            else:
                while True:
                    rand_pos = random.randint(0, 2)
                    if bucket[rand_pos] == 0:
                        dummy_block = bucket[rand_pos]
                        self.stash.append(dummy_block)
                        break

    def remap_block(self, block_id):
        current_bucket_id = self.position_map[block_id]
        available_buckets = [i for i, bucket in enumerate(self.buckets) if self.num_real_blocks[i] < self.max_capacity_bucket]
        if not available_buckets:
            raise Exception("!No Bucket Free!")
        new_bucket_id = random.choice(available_buckets)
        # Swap buckets
        print(f"\nSWAP: {current_bucket_id} <-> {new_bucket_id}")
        self.buckets[current_bucket_id], self.buckets[new_bucket_id] = self.buckets[new_bucket_id], self.buckets[current_bucket_id]
        # Update position map
        self.position_map[block_id] = new_bucket_id

    def evict_path(self):
        """
        Not implemented yet
        """

    def reshuffle(self):
        """
        Not implemented yet
        """

    def print_state(self):
        print("Position Map:", self.position_map)
        print("Stash:", self.stash)
        print("Buckets:")
        for i, bucket in enumerate(self.buckets):
            print("Bucket", i, ":", bucket)


# Usage
blocks_num = 10
size_bucket = 3
ring_oram = RingORAM(blocks_num, size_bucket)
print("\nInitial State:")
ring_oram.print_state()

ring_oram.read_access(5)

print("\nAfter Access:")
ring_oram.print_state()
#timeit \\
