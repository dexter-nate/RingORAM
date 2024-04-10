from Config import *


class RingORAM:

    def __init__(self):
        print(f'number of real blocks:{REAL_BLOCKS}')
        print(f'total number of slots:{SLOTS_NUMBER}')
        print(f'tree height:{TREE_HEIGHT}')
        print(f'total number of bucket:{BUCKET_NUMBER}')
        print(f'bucket size in blocks:{BUCKET_SIZE}')
        print(f'max real block each bucket:{MAX_REAL_BLOCKS}')
        print(f'max dummy block each bucket:{MAX_DUMMY_BLOCKS}')



ring = RingORAM()