from Main.Config import *


def hello():
    # Returns a message indicating that the ORAM client initialization has begun.
    return "[*] ORAM INFO: Hello, Client! | Buckets & Blocks Initialization"


class Block:
    def __init__(self, idx, data, valid, path):
        # Initialize a Block with an index, data, validity flag, and path in the ORAM tree.
        self.idx = idx
        self.data = data
        self.valid = valid
        self.path = path

    def invalidate(self):
        # Mark the block as invalid (i.e., no longer holding meaningful data).
        self.valid = False

    def validate(self):
        # Mark the block as valid (i.e., holding meaningful data).
        self.valid = True

    def set_data(self, new_data):
        # Update the block's data.
        self.data = new_data

    def set_path(self, new_path):
        # Update the path associated with the block in the ORAM tree.
        self.path = new_path

    def __str__(self):
        # Return a string representation of the block.
        return f"Idx: {self.idx}, Data: {self.data}, Valid: {self.valid}, Path: {self.path}"


class Bucket:
    def __init__(self, randomness, bucket_index):
        # Initialize a Bucket with a specified index and randomness generator.
        self.randomness = randomness
        self.bucket_index = bucket_index
        self.count = 0
        self.current_real_blocks = 0
        self.dummies_pos = list(range(BUCKET_SIZE))
        self.real_pos = {}
        self.leaves = self.get_leaves()
        # Initialize the blocks in the bucket; all are initially dummy blocks.
        self.blocks = [Block(-1, 0, True, -1) for _ in range(BUCKET_SIZE)]

    def get_leaves(self):
        # Determine the set of leaves that this bucket is associated with.
        if self.bucket_index == 0:
            # If it's the root node, return all leaves.
            return list(range(LEAVES_OFFSET, LEAVES_OFFSET + LEAVES_NUMBER))
        elif LEAVES_OFFSET <= self.bucket_index < LEAVES_OFFSET + LEAVES_NUMBER:
            # If it's a leaf node, return the bucket index as the only leaf.
            return [self.bucket_index]
        else:
            # For an intermediate node, determine the associated leaves.
            leaves = []
            nodes = [self.bucket_index]
            while nodes:
                node = nodes.pop(0)
                left_child = 2 * node + 1
                right_child = 2 * node + 2

                if LEAVES_OFFSET <= left_child <= LEAVES_OFFSET + LEAVES_NUMBER:
                    leaves.append(left_child)
                elif left_child < LEAVES_OFFSET:
                    nodes.append(left_child)

                if LEAVES_OFFSET <= right_child <= LEAVES_OFFSET + LEAVES_NUMBER:
                    leaves.append(right_child)
                elif right_child < LEAVES_OFFSET:
                    nodes.append(right_child)

            return leaves

    def get_block_offset(self, block_idx):
        # Get the position of a block within the bucket, preferring real blocks.
        if block_idx in self.real_pos.keys():
            offset_real_block = self.real_pos.pop(block_idx)
            return offset_real_block
        else:
            # If the block is a dummy, select a random dummy block position.
            offset_dummy_block = self.randomness.get_rand(self.dummies_pos, element=True)
            self.dummies_pos.remove(offset_dummy_block)
            return offset_dummy_block

    def reset_dummies_pos(self):
        # Reset the dummy positions to the initial state.
        self.dummies_pos = list(range(BUCKET_SIZE))

    def valid_all_block(self):
        # Validate all blocks in the bucket, marking them as valid.
        for block in self.blocks:
            block.validate()

    def __str__(self):
        # Return a string representation of the bucket, including all blocks and associated leaves.
        block_str = "\n\t\t".join(block.__str__() for block in self.blocks)
        leaves_str = ", ".join(str(leaf) for leaf in self.leaves)
        return (f"Idx: {self.bucket_index}, Count: {self.count}, Current RB: {self.current_real_blocks}, "
                f"Real Positions: {self.real_pos}, Dummy Positions: {self.dummies_pos}, "
                f"Leaves: [{leaves_str}]\n\tBlocks:\n\t\t{block_str}")
