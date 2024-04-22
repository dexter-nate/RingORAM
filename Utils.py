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


