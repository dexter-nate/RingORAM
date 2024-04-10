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
            self.blocks = [None] * BUCKET_SIZE  # Lista per memorizzare gli oggetti Block
            self.bucket_position_map = {}
            self.current_real_block = 0

        def __str__(self):
            # Estrai tutti i dati dai blocchi e crea una lista di tuple (data, is_valid, block_index)
            data_list = [(block.data, block.valid, block.block_index) for block in self.blocks if block is not None]
            return str(data_list)  # Converte la lista di tuple in una stringa

    class Block:
        def __init__(self, data, block_index):
            self.valid = True
            self.data = data
            self.block_index = block_index

        def __str__(self):
            return f'data={self.data}, is_valid={self.valid}, block_index={self.block_index}'


    def __init__(self):
        print(f'number of real blocks:{REAL_BLOCKS}')
        print(f'total number of slots:{SLOTS_NUMBER}')
        print(f'tree height:{TREE_HEIGHT}')
        print(f'total number of bucket:{BUCKET_NUMBER}')
        print(f'bucket size in blocks:{BUCKET_SIZE}')
        print(f'max real block each bucket:{MAX_REAL_BLOCKS}')
        print(f'max dummy block each bucket:{MAX_DUMMY_BLOCKS}')
        print(f'leaf number:{LEAF_NUMBER}')
        print(f'leaves start at index:{LEAVES_OFFSET}')
        self.position_map = {}
        self.buckets = [RingORAM.Bucket() for _ in range(BUCKET_NUMBER)]
        self.init_position_map()
        self.init_buckets()
        self.print_state()

    def init_position_map(self):
        for i in range(REAL_BLOCKS):
            random_path = randint(0, LEAF_NUMBER - 1)
            self.position_map[i] = random_path

    def init_buckets(self):
        for block_id, random_path in self.position_map.items():
            leaf_id = choose_leaf_id(LEAVES_OFFSET, random_path)
            real_path = generate_path(leaf_id)
            inserted = False
            for bucket_index in real_path:
                if self.buckets[bucket_index].current_real_block < MAX_REAL_BLOCKS:
                    inserted = True
                    data = RingORAM.Block(f'access block:{block_id}', block_id)
                    block_index_in_bucket = randint(0, BUCKET_SIZE - 1)
                    self.buckets[bucket_index].blocks[block_index_in_bucket] = data
                    self.buckets[bucket_index].bucket_position_map[block_index_in_bucket]=data
                    break
            if not inserted:
                print('Error - No Buckets Free')

    def print_state(self):
        print("Position Map:", self.position_map)
        print("Buckets:")
        for i, bucket in enumerate(self.buckets):
            print("Bucket", i, ":", bucket)

ring = RingORAM()
