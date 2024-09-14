from Main.RingBridge import *
import random

# Initialize the RingBridge ORAM system.
ring = RingBridge()

# Print the initial state of the ORAM system.
ring.print_state()

# Perform a series of operations.
for i in range(10):
    block_idx = random.randint(0, REAL_BLOCKS_NUMBER - 1)  # Select a random block index.

    # Alternate between read and write operations.
    if i % 2 == 0:
        ring.access(block_idx, 'R', None)  # Perform a read operation.
    else:
        ring.access(block_idx, 'W', i)  # Perform a write operation with data `i`.

    print('#' * 150)  # Print a separator for clarity.

# Print the final state of the ORAM system.
ring.print_state()
