from RingBridge import *


ring = RingBridge()
# ALL OPS
for _ in range(100):
    ring.access(1, 'R', None)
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
