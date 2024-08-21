from RingBridge import RingBridge
from random import randint
from time import sleep
from Config import *
from Utils import *


def test_access(level):
    # Function to test the ORAM system by performing a series of read and write operations.
    oram = RingBridge()

    # Determine the number of accesses based on the test level.
    if level == 1:
        access_number = 1000
    elif level == 2:
        access_number = 10000
    else:
        access_number = 100000

    # Perform the specified number of accesses.
    for i in range(access_number):
        block_id = randint(0, REAL_BLOCKS_NUMBER - 1)  # Randomly select a block ID.
        op = randint(0, 1)  # Randomly determine whether to read or write.
        print(f"[*] ORAM TEST: {i}-TH ACCESS")

        if op == 0:
            # Perform a read operation.
            oram.access(block_id, 'R', new_data=None)
        else:
            # Perform a write operation with the current iteration index as the new data.
            oram.access(block_id, 'W', new_data=i)

    # After completing the operations, check the integrity of the storage.
    check_storages(oram)


def check_storages(oram):
    # Function to verify that all blocks are correctly stored either in the tree or in the stash.
    reset = '\033[0m'  # ANSI code to reset text color.

    for block_id in oram.position_map.map:
        leaf_id = oram.position_map.get_position(block_id)
        path = generate_path(leaf_id)
        found = False

        # Check if the block is in the path of buckets.
        for bucket_id in path:
            bucket = oram.buckets[bucket_id]
            if block_id in bucket.real_pos:
                found = True
                break

        if not found:
            # If the block is not found in the tree, check if it's in the stash.
            if oram.stash.search_block(block_id) is None:
                red = '\033[91m'  # ANSI code to set text color to red.
                print(red + f'[FAILURE] TEST FAILED: BLOCK {block_id} NOT FOUND IN TREE OR IN STASH')
                exit(1)  # Exit with an error code if the block is missing.

    green = '\033[92m'  # ANSI code to set text color to green.
    print(green + f'[SUCCESS] TEST PASSED')


# Select a random test level and start the test.
n = randint(1, 3)
print(f'... TEST LEVEL {n} STARTS ...')
sleep(1)  # Pause for a second before starting the test.
test_access(n)
