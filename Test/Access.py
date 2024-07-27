from RingBridge import RingBridge
from random import randint
from time import sleep
from Config import *
from Utils import *


def test_access(level):
    oram = RingBridge()
    if level == 1:
        access_number = 1000
    elif level == 2:
        access_number = 10000
    else:
        access_number = 100000

    for i in range(access_number):
        block_id = randint(0, REAL_BLOCKS_NUMBER-1)
        op = randint(0, 1)
        print(f"[*] ORAM TEST: {i}-TH ACCESS")
        if op == 0:
            oram.access(block_id, 'R', new_data=None)
        else:
            oram.access(block_id, 'W', new_data=i)

    check_storages(oram)


def check_storages(oram):
    reset = '\033[0m'
    for block_id in oram.position_map.map:
        leaf_id = oram.position_map.get_position(block_id)
        path = generate_path(leaf_id)
        found = False
        for bucket_id in path:
            bucket = oram.buckets[bucket_id]
            if block_id in bucket.real_pos:
                found = True
                break

        if not found:
            if oram.stash.search_block(block_id) is None:
                red = '\033[91m'
                print(red + f'[FAILURE] TEST FAILED: BLOCK {block_id} NOT FOUND IN TREE OR IN STASH')
                exit(1)

    green = '\033[92m'
    print(green + f'[SUCCESS] TEST PASSED')


n = randint(1, 3)
print(f'... TEST LEVEL {n} STARTS ...')
sleep(1)
test_access(n)
