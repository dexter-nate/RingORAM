from Config import *

'''
Utils function used both by server storage and client storage
'''


# Function that return the list of bucket index along the path from leaf_id to root
def generate_path(leaf_id):
    path = [leaf_id]
    while leaf_id > 0:
        leaf_id = math.ceil(leaf_id / 2) - 1
        path.append(leaf_id)
    return path


def generate_evict_list(leaf_lb, leaf_ub):
    tmp = list(range(leaf_lb, leaf_ub))
    midpoint = len(tmp) // 2
    first_half, second_half = tmp[:midpoint], tmp[midpoint:]
    evict_list = []
    for leaf1, leaf2 in zip(first_half, second_half):
        evict_list.append(leaf1)
        evict_list.append(leaf2)
    return evict_list
