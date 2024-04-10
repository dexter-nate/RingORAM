import math

# Number of children for nodes
CHILD_FOR_BUCKET = 2

# N - size express as number of real block
REAL_BLOCKS = CHILD_FOR_BUCKET**3-1

# Scalar to expand real_block with dummy block
# Ideal implementation should go from 6n to 8n, real goes from 2n to 4n
SC = 6

# Physical ORAM tree needs roughly 2N to 4N - Total number of slots that bucket reserved for real and dummy data
SLOTS_NUMBER = SC * REAL_BLOCKS

# Depth of the three ORAM
TREE_HEIGHT = math.ceil(math.log(REAL_BLOCKS, CHILD_FOR_BUCKET))-1

# Number of leaves
LEAF_NUMBER = CHILD_FOR_BUCKET**TREE_HEIGHT

# Total bucket in the tree
BUCKET_NUMBER = CHILD_FOR_BUCKET ** (TREE_HEIGHT + 1) - 1

# Bucket size in total slots hold
BUCKET_SIZE = math.ceil(SLOTS_NUMBER/BUCKET_NUMBER)

# Z - reserved slots for real data each bucket
MAX_REAL_BLOCKS = math.ceil(0.3 * BUCKET_SIZE)  # math.ceil(BUCKET_SIZE/SC)

# S - reserved slots for dummy data each bucket
MAX_DUMMY_BLOCKS = BUCKET_SIZE - MAX_REAL_BLOCKS

# Index where leaves start
LEAVES_OFFSET = BUCKET_NUMBER-LEAF_NUMBER

# Byte len of data
BLOCK_DATA_LENGTH = 8

# Evict frequency
EVICT_RATE = -1

# Stash capacity in number of block
STASH_SIZE = MAX_DUMMY_BLOCKS * (TREE_HEIGHT + 1)
