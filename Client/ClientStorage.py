# from Position_map import *
from Client.Stash import *
from CustomRandom import *

class ClientStorage:
    def __init__(self,randomness):
        # self.position_map = PositionMap()
        self.position_map = {}
        self.stash = Stash()
        self.randomness = randomness

    def __str__(self):
        return (f'[CLIENT INFO ]\tposition map: {self.position_map} \n\t'
                f'stash : {self.stash}')

    """
    method used to start the oram protocolo ,sent to server
    """

    def client_hello(self):
        # should send to server the number of block but are defined
        return

    def init_posmap(self, secret_state):
        for index, state in enumerate(secret_state):
            self.position_map.update({index: state})
            # return ok to server

    def get_path(self, block_id):
        return self.position_map[block_id]

    def update_path(self, block_id, new_path):
        self.position_map.update({block_id: new_path})

    def search_in_stash(self, block_id):
        return self.stash.search_block(block_id)

    def update_stash(self, block):
        # assert(isinstance(Block,block))
        self.stash.add(block)

    def get_random_block_from_stash(self):
        random_index = self.randomness.get_random_index(self.stash.stash)
        return self.stash.fetch_block_by_index(random_index)
