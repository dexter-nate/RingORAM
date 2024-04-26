from Position_map import *
from Stash import *


class ClientStorage:
    def __init__(self):
        # self.position_map = PositionMap()
        self.position_map = {}
        self.stash = Stash()

    """
    method used to start the oram protocolo ,sent to server
    """
    def client_hello(self):
        #should send to server the number of block but are defined
        return

    def init_posmap(self,secret_state):
        for state,index in enumerate(secret_state):
            self.position_map.update({index:state})
            #return ok to server
