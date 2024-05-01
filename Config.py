import math

# Number of children for nodes
CHILD_FOR_BUCKET = 2

# N - Size express as number of real block
REAL_BLOCKS_NUMBER = CHILD_FOR_BUCKET ** 2 - 1

# Scalar to expand real_block with dummy block - Ideal implementation should go from 6n to 8n, real goes from 2n to 4n
SC = 8

# Physical ORAM tree needs roughly 2N to 4N - Total number of slots that bucket reserved for real and dummy data
SLOTS_NUMBER = SC * REAL_BLOCKS_NUMBER

# Depth of the three ORAM
TREE_HEIGHT = math.ceil(math.log(REAL_BLOCKS_NUMBER, CHILD_FOR_BUCKET)) - 1

# Number of leaves
LEAVES_NUMBER = CHILD_FOR_BUCKET ** TREE_HEIGHT

# Total bucket in the tree
BUCKETS_NUMBER = CHILD_FOR_BUCKET ** (TREE_HEIGHT + 1) - 1

# Bucket size in total slots hold
BUCKET_SIZE = math.ceil(SLOTS_NUMBER / BUCKETS_NUMBER)

# Z - max slots for real data each bucket
# MAX_REAL_BLOCKS = math.ceil(0.3 * BUCKET_SIZE)  # math.ceil(BUCKET_SIZE/SC)
MAX_REAL_BLOCKS = math.ceil(0.5 * BUCKET_SIZE)

# S - reserved slots for dummy data each bucket
MAX_DUMMY_BLOCKS = BUCKET_SIZE - MAX_REAL_BLOCKS

# Index where leaves start
LEAVES_OFFSET = BUCKETS_NUMBER - LEAVES_NUMBER

# Byte len of data
BLOCK_DATA_LENGTH = 8

# Evict frequency
EVICT_RATE = 3

# Stash capacity in number of block
STASH_SIZE = MAX_DUMMY_BLOCKS * (TREE_HEIGHT + 1)
