import math

# Number of children for each node in ORAM tree.
CHILD_FOR_BUCKET = 2

# N - Number of real blocks in the ORAM system.
REAL_BLOCKS_NUMBER = 2**3 - 1

# SCALAR (SC) - Multiplier to determine total number of slots, including real and dummy blocks.
SC = 8

# Total number of slots in ORAM tree, considering both real and dummy blocks.
SLOTS_NUMBER = SC * REAL_BLOCKS_NUMBER

# Depth of ORAM tree, determined by the number of real blocks and the branching factor.
TREE_HEIGHT = math.ceil(math.log(REAL_BLOCKS_NUMBER, CHILD_FOR_BUCKET)) - 1

# Total number of leaves in ORAM tree.
LEAVES_NUMBER = CHILD_FOR_BUCKET ** TREE_HEIGHT

# Total number of buckets in ORAM tree.
BUCKETS_NUMBER = CHILD_FOR_BUCKET ** (TREE_HEIGHT + 1) - 1

# Size of each bucket, which indicates total number of slots (real + dummy) it can hold.
BUCKET_SIZE = math.ceil(SLOTS_NUMBER / BUCKETS_NUMBER)

# Z - Maximum number of slots reserved for real blocks in each bucket.
MAX_REAL_BLOCKS = math.ceil(0.5 * BUCKET_SIZE)

# S - Number of slots reserved for dummy blocks in each bucket.
RES_DUMMY_BLOCKS = BUCKET_SIZE - MAX_REAL_BLOCKS

# Index where leaves start (useful for addressing in ORAM).
LEAVES_OFFSET = BUCKETS_NUMBER - LEAVES_NUMBER

# Length of data in each block, expressed in bytes.
BLOCK_DATA_LENGTH = 8

# Frequency at which eviction operations should occur in ORAM system.
EVICT_RATE = 3

# Capacity of stash (temporary storage) in terms of number of blocks it can hold.
STASH_SIZE = RES_DUMMY_BLOCKS * (TREE_HEIGHT + 1)
