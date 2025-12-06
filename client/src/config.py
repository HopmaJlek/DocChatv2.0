class ClientConfig:
    SERVER_HOST = "localhost"
    SERVER_PORT = 5000
    WS_RECONNECT_TIMEOUT = 5
    
    @property
    def BASE_URL(self):
        return f"http://{self.SERVER_HOST}:{self.SERVER_PORT}/api"
    
    @property
    def WS_URL(self):
        return f"ws://{self.SERVER_HOST}:{self.SERVER_PORT}"
    
config = ClientConfig()