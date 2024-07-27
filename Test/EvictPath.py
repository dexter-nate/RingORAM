from RingBridge import RingBridge
from random import randint
from time import sleep
from Config import *
from Utils import *


def test_evict_path(level):
    oram = RingBridge()
    if level == 1:
        evict_number = 10
    elif level == 2:
        evict_number = 100
    else:
        evict_number = 1000
    # Every 3 (= EVICT_RATE) access --> 1 evict
    path = []
    num_real_blocks = 0
    for i in range(evict_number):
        evict_idx = i % len(oram.evict_list)
        block_id = randint(0, REAL_BLOCKS_NUMBER - 1)
        for j in range(EVICT_RATE):
            if j == EVICT_RATE - 1:
                print(f"[*] ORAM TEST: {i}-TH EVICT")
                path = generate_path(oram.evict_list[evict_idx])
                num_real_blocks = count_real_blocks(oram, path)
                print(f'NUM REAL BLOCKS: {num_real_blocks}')

            oram.access(block_id, 'R', new_data=None)

            # Verify Correctness
            if j == EVICT_RATE - 1:
                cardinalities = divide_into_groups(num_real_blocks, MAX_REAL_BLOCKS)
                for idx in range(len(cardinalities)):
                    bucket_id = path[idx]
                    bucket = oram.buckets[bucket_id]
                    if bucket.current_real_blocks != cardinalities[idx]:
                        red = '\033[91m'
                        print(red + '[FAILURE] TEST FAILED')
                        exit(1)

    green = '\033[92m'
    print(green + f'[SUCCESS] TEST PASSED')


def count_real_blocks(oram, path):
    n = 0
    for bucket_id in path:
        bucket = oram.buckets[bucket_id]
        n += bucket.current_real_blocks
    if n + len(oram.stash.stash) < MAX_REAL_BLOCKS * len(path):
        return n + len(oram.stash.stash)
    else:
        return MAX_REAL_BLOCKS * len(path)


def divide_into_groups(total, group_size):
    num_groups = total // group_size
    remainder = total % group_size
    groups = [group_size] * num_groups
    if remainder != 0:
        groups.append(remainder)
    return groups


n = randint(1, 3)
print(f'... TEST LEVEL {n} STARTS ...')
sleep(1)
test_evict_path(n)
