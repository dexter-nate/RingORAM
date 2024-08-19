from RingBridge import *
import random


ring = RingBridge()

ring.print_state()

# ALL OPS
for i in range(10):
    block_idx = random.randint(0, REAL_BLOCKS_NUMBER-1)
    if i % 2 == 0:
        ring.access(block_idx, 'R', None)
    else:
        ring.access(block_idx, 'W', i)

    print('#' * 150)

ring.print_state()

"""
# READ BLOCK 0
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.print_state()
"""

""""
# READ & WRITE BUCKET 2
ring.print_state()
ring.read_bucket(2)
ring.print_state()
ring.write_bucket(2)
ring.print_state()
"""

"""
# RESHUFFLE BUCKET 0
ring.print_state()
ring.access(0, 'R', new_data=None)
ring.access(1, 'R', new_data=None)
ring.access(2, 'R', new_data=None)
ring.access(0, 'R', new_data=None)
"""

"""
# EVICT PATH
ring.print_state()
ring.evict_path()
ring.evict_path()
ring.print_state()
"""
