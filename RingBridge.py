from Utils import *
from Randomness.CustomRandom import *
from Log.Logger import *
from Server import ServerStorage
from Client import ClientStorage

randomness = CustomRandom()


class RingBridge:
    def __init__(self):
        """
        Initialize the RingBridge:
        - Set up server and client loggers
        - Initialize client storage structures
        - Initialize ORAM buckets
        - Assign random positions to real blocks
        - Insert real blocks into ORAM tree
        - Prepare eviction list
        """
        # Initialize loggers for server and client
        self.server_logger = Logger('oram_server.log')
        self.client_logger = Logger('oram_client.log')
        self.server_logger.clear_log()
        self.client_logger.clear_log()

        # Log initial messages
        hello_c = ClientStorage.hello()
        print(hello_c)
        self.client_logger.log_message(hello_c)

        hello_s = ServerStorage.hello()
        print(hello_s)
        self.server_logger.log_message(hello_s)

        # Log ORAM initialization parameters
        init_params = (
            f'[*] ORAM INFO: INITIALIZATION --> TREE HEIGHT: {TREE_HEIGHT} -- '
            f'LB LEAVES: {LEAVES_OFFSET} -- # LEAVES: {LEAVES_NUMBER} -- '
            f'# RB: {REAL_BLOCKS_NUMBER} -- # SLOTS: {SLOTS_NUMBER} -- '
            f'# BUCKETS: {BUCKETS_NUMBER} -- MAX RB BUCKET: {MAX_REAL_BLOCKS} -- '
            f'RES DB BUCKET: {RES_DUMMY_BLOCKS}'
        )
        print(init_params)
        self.server_logger.log_message(init_params)

        # Start inserting all dummy blocks
        self.buckets = [ServerStorage.Bucket(randomness, i) for i in range(BUCKETS_NUMBER)]

        # Initialize ClientStorage structures
        self.position_map = ClientStorage.PositionMap()
        self.stash = ClientStorage.Stash()

        # Assign a random leaf for each real block
        self.init_position_map()
        init_pos_map = '[*] ORAM INFO: INITIALIZATION --> POS MAP: ' + self.position_map.__str__()
        print(init_pos_map)
        self.client_logger.log_message(init_pos_map)

        # Insert real blocks into the ORAM tree
        self.init_buckets()

        # Initialize round and eviction list
        self.round = 0
        self.index_evict_list = -1
        self.evict_list = generate_evict_list(LEAVES_OFFSET, BUCKETS_NUMBER)

    def init_position_map(self):
        """
        Initialize the position map with random paths for real blocks.
        """
        for i in range(REAL_BLOCKS_NUMBER):
            rand_path = randomness.get_rand()
            self.position_map.set_position(i, rand_path)

    def init_buckets(self):
        """
        Insert real blocks into the ORAM buckets based on their assigned paths.
        """
        for block_idx, rand_path in self.position_map.map.items():
            leaf_id = rand_path
            path = generate_path(leaf_id)
            block = ServerStorage.Block(block_idx, block_idx, True, rand_path)
            block.set_data(block.data)
            for bucket_idx in path:
                bucket = self.buckets[bucket_idx]
                if bucket.current_real_blocks < MAX_REAL_BLOCKS:
                    rand_offset = randomness.get_rand(bucket.dummies_pos, element=True)
                    bucket.dummies_pos.remove(rand_offset)
                    bucket.real_pos[block_idx] = rand_offset
                    bucket.blocks[rand_offset] = block
                    bucket.current_real_blocks += 1
                    break

    def access(self, block_idx, operation, new_data):
        """
        Access a block by its index:
        - Update the block's path
        - Read the block from the current path or stash
        - Perform the operation (read or write)
        - Update the stash and handle eviction and reshuffling
        """
        # Generate a new random path for the block
        new_rand_path = randomness.get_rand()

        # Retrieve the current path of the block and update it with the new path
        current_rand_path = self.position_map.get_position(block_idx)
        self.position_map.set_position(block_idx, new_rand_path)

        # Read the block from the current path
        block = self.read_path(current_rand_path, block_idx)

        found_in_stash = False
        # If block is not found, search in the stash
        if block.idx == -1:
            found_in_stash = True
            block = self.stash.search_block(block_idx)

        # Perform the operation: read or write
        if operation == 'R':
            # Read operation (no action needed in this implementation)
            pass
        else:
            # Write operation: update the block data
            block.set_data(new_data)

        # Log the access information
        if found_in_stash:
            access_info = (
                f"[*] ORAM INFO: ACCESS BLOCK [ID: {block.idx} | DATA: {block.data}] -- "
                f"OPERATION {operation} -- CURRENT READ PATH: {current_rand_path} -- "
                f"NEW PATH: {new_rand_path} - (S)"
            )
        else:
            access_info = (
                f"[*] ORAM INFO: ACCESS BLOCK [ID: {block.idx} | DATA: {block.data}] -- "
                f"OPERATION {operation} -- CURRENT READ PATH: {current_rand_path} -- "
                f"NEW PATH: {new_rand_path} - (T)"
            )
        print(access_info)
        self.server_logger.log_message(access_info)
        self.client_logger.log_message(access_info)

        # Add the block to the stash with the new path
        stash_block = ServerStorage.Block(block_idx, block.data, True, new_rand_path)
        self.stash.add_block(stash_block)

        # Update the round counter and handle eviction if necessary
        self.round = (self.round + 1) % EVICT_RATE
        if self.round == 0:
            self.evict_path()

        # Perform early reshuffling based on the current path
        self.early_reshuffle(current_rand_path)

    def read_path(self, current_bucket_idx, block_idx):
        """
        Read a block from the path in the current bucket index.
        - Traverse the path to find the block
        - Remove the block from the bucket and update the stash
        """
        res = block = None
        # Generate the path from the current bucket index
        path = generate_path(current_bucket_idx)
        for bucket_idx in path:
            bucket = self.buckets[bucket_idx]
            block_offset = bucket.get_block_offset(block_idx)
            block = bucket.blocks[block_offset]
            if block.idx != -1:
                # If the block is found, replace it with a dummy block
                bucket.blocks[block_offset] = ServerStorage.Block(-1, 0, False, -1)
                bucket.current_real_blocks -= 1
                res = block
            block.invalidate()
            bucket.count += 1

        # Return the block if found; otherwise, return the last read block (could be a dummy)
        if res is not None:
            return res
        return block

    def evict_path(self):
        """
        Evict the path for a given leaf ID:
        - Update the index for the next leaf ID to evict.
        - Generate the path for the selected leaf ID.
        - Read the buckets in reverse order along the path.
        - Write the buckets in the order of the path and reset their count.
        """
        # Move to the next leaf ID in the eviction list
        self.index_evict_list = (self.index_evict_list + 1) % len(self.evict_list)
        leaf_id = self.evict_list[self.index_evict_list]

        # Generate the path for the selected leaf ID
        path = generate_path(leaf_id)
        evict_info = (
            f"[*] ORAM INFO: EVICT PATH -- LEAF ID (G): {leaf_id} -- "
            f"PATH: {list(reversed(path))} --> {path}"
        )
        print(evict_info)
        self.server_logger.log_message(evict_info)

        # Read each bucket along the path in reverse order
        for bucket_idx in reversed(path):
            self.read_bucket(bucket_idx)

        # Write each bucket along the path in order and reset the count
        for bucket_idx in path:
            self.write_bucket(bucket_idx)
            bucket = self.buckets[bucket_idx]
            bucket.count = 0

    def read_bucket(self, bucket_idx):
        """
        Read all real blocks from the specified bucket:
        - Move real blocks to the stash.
        - Replace real blocks with dummy blocks.
        """
        z = 0
        bucket = self.buckets[bucket_idx]

        # Copy the real positions to avoid modification during iteration
        real_pos_copy = list(bucket.real_pos.keys())

        for block_idx in real_pos_copy:
            z += 1
            offset_real_block = bucket.get_block_offset(block_idx)
            block = bucket.blocks[offset_real_block]
            bucket.current_real_blocks -= 1
            self.stash.add_block(block)
            bucket.blocks[offset_real_block] = ServerStorage.Block(-1, 0, True, -1)  # substitute real with dummy
            rb_info = (
                f"[*] ORAM INFO: R BUCKET {bucket_idx} -- R REAL BLOCK [ID: {block.idx} | "
                f"DATA: {block.data}] --> STASH"
            )
            print(rb_info)
            self.server_logger.log_message(rb_info)

        # Log dummy block read information
        for j in range(z, MAX_REAL_BLOCKS):
            offset_dummy_block = bucket.get_block_offset(j)
            block = bucket.blocks[offset_dummy_block]
            print(f"[*] ORAM INFO: R BUCKET {bucket_idx} -- READ DUMMY BLOCK {block}")

        db_info = f"[*] ORAM INFO: R BUCKET {bucket_idx} -- R {MAX_REAL_BLOCKS - z} DUMMY BLOCKS"
        print(db_info)
        self.server_logger.log_message(db_info)

    def write_bucket(self, bucket_idx):
        """
        Write blocks from the stash to the specified bucket:
        - Reset dummy positions and validate all blocks.
        - Insert blocks from the stash into the bucket.
        """
        bucket = self.buckets[bucket_idx]
        bucket.reset_dummies_pos()  # Reset the positions for dummy blocks
        bucket.valid_all_block()  # Mark all blocks as valid

        # Use a copy of the stash to avoid modifying the list during iteration
        for block in self.stash.stash[:]:
            if block.path in bucket.leaves:
                pos_block = self.stash.stash.index(block)
                block = self.stash.stash.pop(pos_block)

                rand_offset = randomness.get_rand(bucket.dummies_pos, element=True)
                bucket.dummies_pos.remove(rand_offset)
                bucket.real_pos[block.idx] = rand_offset
                bucket.blocks[rand_offset] = block
                bucket.current_real_blocks += 1

                writing_info = (
                    f"[*] ORAM INFO: W BUCKET {bucket_idx} -- W BLOCK [ID: {block.idx} | "
                    f"DATA: {block.data}]"
                )
                print(writing_info)
                self.server_logger.log_message(writing_info)

                # Stop writing if the bucket is full
                if bucket.current_real_blocks == MAX_REAL_BLOCKS:
                    break

    def early_reshuffle(self, leaf_index):
        """
        Perform early reshuffling for the specified leaf index:
        - Generate the path for the leaf index.
        - Check if reshuffling is needed and perform it if necessary.
        """
        path = generate_path(leaf_index)
        for bucket_index in reversed(path):
            bucket = self.buckets[bucket_index]
            if bucket.count >= RES_DUMMY_BLOCKS:
                reshuffle_info = f"[*] ORAM INFO: RESHUFFLE BUCKET {bucket_index}"
                print(reshuffle_info)
                self.server_logger.log_message(reshuffle_info)

                # Perform read and write operations for reshuffling
                self.read_bucket(bucket_index)
                self.write_bucket(bucket_index)
                bucket.count = 0

    def print_state(self):
        """
        Print the current state of the ORAM system:
        - Display the position map.
        - Show the state of each bucket.
        - Print the stash if it's not empty.
        """
        print("\nPosition Map:")
        print(self.position_map.__str__())

        print("\nBuckets:")
        for i, bucket in enumerate(self.buckets):
            print(f"\t{bucket.__str__()}")

        if len(self.stash.stash) == 0:
            print("\n!Empty Stash!")
        else:
            print("\nStash:")
            print(self.stash.__str__())
        print()
