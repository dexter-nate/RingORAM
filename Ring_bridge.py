from Server.Server_storage import *
from Client.Client_storage import *
from Config import *
"""
class that declare the interaction between CLient/Server storage and implements the access method   
"""

class ring_bridge():


    def __init__(self):
        self.client_storage = ClientStorage()
        self.server_storage = ServerStorage()
        set_initial_state()

"""
method that setup the initial state of both ORAM Tree and Client position map
"""
def set_initial_state(self):
    print(f'[ORAM INFO ]\tinitializing storages......')
    self.client_storage.client_hello()
    client_state = self.server_storage.server_hello()
    self.client_storage.init_posmap(client_state)
    print(f'[ORAM INFO ]\tclient and server succesfully connected......')


