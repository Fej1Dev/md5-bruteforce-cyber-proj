import select
import socket
import string
import math
import json
from collections.abc import Buffer
from collections import deque
Host="127.0.0.1"
Port=12345
class ChatServer:
    def __init__(self, port,letters=string.ascii_letters,hashh="",Length=5):
        self.port = port
        self.server_socket = socket.socket()
        self.server_socket.bind(('', port))
        self.server_socket.listen()
        self.clients = []
        self.letters=letters
        self.counter=0
        self.hashh=hashh
        self.length=Length #אורך הסיסמה
        self.packets = 10
        self.message_queue = deque()
        self.first = 0
        self.modulo = 0


    def run(self):
        while True:
            #message=self.get_message()
            readable,_,_ = select.select([self.server_socket] + self.clients, [], [])
            for socket in readable:
                if socket is self.server_socket:

                    self.accept_client()
                else:
                    self.handle_client(socket)
    def accept_client(self):
        client_socket, address = self.server_socket.accept()
        self.clients.append(client_socket)
        print(get_pretty_address(address) + " Connected")
    def handle_client(self, client_socket):
        while:
        
    def get_message(self):
        if(self.counter<=len(self.letters)):
            self.counter=+1
            return [self.letters,self.length,self.hashh,self.letters[self.counter-1]]
        else:
            return [0,0,0,0]

    # is this really needed? maybe for a later version
    # def broadcast(self, message):
    #     for client in list(self.clients):
    #         if client in self.names:
    #             self.send_to(client, message)

    def send_bytes_to_client(self, client_socket: socket.socket, bytes: Buffer):
        try:
            client_socket.send(bytes)
        except OSError:
            self.remove_client(client_socket)

    def remove_client(self, client_socket: socket.socket):
        try:
            self.clients.remove(client_socket)
            print(get_pretty_ip(client_socket) + " has disconnected")
        except ValueError:
            print(get_pretty_ip(client_socket) + " has already been disconnected")

    def calculate_a(self):
        if len(self.clients) == 0:
            return 0
        return (math.pow(len(self.letters),self.length))/(len(self.clients)*self.packets)
    
    def create_message(self):
        message = self.message_queue.popleft()
        if message == None:
            message = self.create_message_dict(self.letters,self.length,self.hashh,self.first,min(self.first+self.calculate_a(),(math.pow(len(self.letters),self.length))-1))

    @staticmethod
    def create_message_dict(char,length,hashh,first,last):
        return {"chars":char, "length":length, "hash":hashh, "first":first,"last":last}

def get_pretty_ip(s: socket.socket):
    return get_pretty_address(s.getsockname())
def get_pretty_address(address: socket._RetAddress):
    return f"{address[0]}:{address[1]}"

        
if __name__ == "__main__":
    ChatServer(11368).run()



#data=client_socket.recv(4096)
#def handle_message(self, client_socket, message):
        #if client_socket not in self.names:
            #name = message or "Anonymous"
            #self.names[client_socket] = name
            #print(name, "joined the chat")
            #self.send_to(client_socket, f"welcome to the chat {name}")
        #elif message:
            #full_message = f"{self.names[client_socket]}: {message}"
            #self.broadcast(full_message, exclude=client_socket)

#if not data:
          #  self.remove_client(client_socket)
          #  return
        #for line in data.decode("utf-8").splitlines():
            #if client_socket not in self.clients:
            #    break
            #self.handle_message(client_socket, line.strip())