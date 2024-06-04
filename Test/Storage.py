from RingOram import RingORAM
from random import randint
from Config import *
from Randomness.CustomRandom import *
from Utils import *

"""
    test based on running ORAM and check the correctness between client and server storage
    three level based on number of real block,for each level another three level based on number of iteration
    for run test need to modify parameters in Config class
"""

"""
    test level 1 : 2**10 blocks
            1.1 >> 1'000 access
            1.2 >> 5'000 access
            1.3 >> 20'000 access
            
"""


def test1(level):

    oram = RingORAM()
    if level==1:
        access_number = 1000
    elif level==2:
        access_number = 5000
    else :
        access_number = 20000

    for i in range(access_number):
        block_id = randint(0, REAL_BLOCKS_NUMBER-1)  # choose random block to access
        op = randint(0, 1)  # choose read or write operation
        print(f'[TEST {level}]\t{i}-th access; block: {block_id}; op: {'Read' if op == 0 else 'Write'}')
        if op == 0:
            oram.access(block_id, 'R', new_data=None)
        else:
            oram.access(block_id, 'W', new_data=i)

    check_storages(oram)



def check_storages(oram):
    for block_id in oram.position_map:
        leaf_id = oram.position_map[block_id]
        path = generate_path(leaf_id)
        found = False
        for bucket_id in path:
            bucket = oram.buckets[bucket_id]
            if block_id in bucket.real_pos:
                found = True
                break

        if not found :
            if oram.search_in_stash(block_id) is None:
                print(f'[FAILURE]\tblock: {block_id} not found in oram either in stash')
                exit(1)

    print(f'[*]\t\ttest passed')


# 2**10 real blocks
test1(1)
# test1(2)
# test1
