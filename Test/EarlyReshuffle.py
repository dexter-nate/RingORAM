from RingBridge import RingBridge
from random import randint
from time import sleep
from Config import *
from Utils import *


def test_early_reshuffle(level):
    oram = RingBridge()
    if level == 1:
        reshuffle_number = 10
    elif level == 2:
        reshuffle_number = 100
    else:
        reshuffle_number = 1000

    for i in range(reshuffle_number*4):
        block_id = randint(0, REAL_BLOCKS_NUMBER-1)
        if (i+1) % RES_DUMMY_BLOCKS == 0:
            leaf_id = oram.position_map.get_position(block_id)
            path = generate_path(leaf_id)

            num_exp_rb = 0
            stash_size = len(oram.stash.stash)
            for bucket_idx in path:
                num_exp_rb, stash_size = count_expected_real_blocks(oram, bucket_idx, stash_size)

            oram.access(block_id, 'R', None)

            # Verify Correctness on the root node
            for bucket_idx in path:
                bucket = oram.buckets[bucket_idx]
                if bucket_idx == 0 and bucket.current_real_blocks != num_exp_rb:
                    red = '\033[91m'
                    print(red + '[FAILURE] TEST FAILED')
                    exit(1)
        else:
            oram.access(block_id, 'R', None)

    green = '\033[92m'
    print(green + f'[SUCCESS] TEST PASSED')


def count_expected_real_blocks(oram, bucket_idx, stash_size):
    bucket = oram.buckets[bucket_idx]
    res_tmp = stash_size + bucket.current_real_blocks
    if stash_size > 0 and bucket.current_real_blocks < MAX_REAL_BLOCKS:
        size_tmp = MAX_REAL_BLOCKS - bucket.current_real_blocks
        if stash_size > size_tmp:
            stash_size -= size_tmp
        else:
            stash_size = 0
    if res_tmp < MAX_REAL_BLOCKS:
        return res_tmp, stash_size
    return MAX_REAL_BLOCKS, stash_size


n = randint(1, 3)
print(f'... TEST LEVEL {n} STARTS ...')
sleep(1)
test_early_reshuffle(n)
