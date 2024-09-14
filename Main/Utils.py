from Main.Config import *


def generate_path(leaf_id):
    path = [leaf_id]  # Initialize the path with the given leaf ID
    while leaf_id > 0:
        # Calculate the parent node's ID and move up the tree
        leaf_id = math.ceil(leaf_id / 2) - 1
        path.append(leaf_id)  # Add the parent node ID to the path
    return path  # Return the full path from leaf to root


def generate_evict_list(leaf_lb, leaf_ub):
    tmp = list(range(leaf_lb, leaf_ub))  # Create a list of leaf IDs in the range
    midpoint = len(tmp) // 2  # Find the midpoint of the list
    first_half, second_half = tmp[:midpoint], tmp[midpoint:]  # Split the list into two halves
    evict_list = []
    for leaf1, leaf2 in zip(first_half, second_half):
        evict_list.append(leaf1)  # Add leaf ID from the first half
        evict_list.append(leaf2)  # Add leaf ID from the second half
    return evict_list  # Return the balanced eviction list
