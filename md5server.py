import select
import socket
import string
import json
from collections import deque

class ChatServer:
    EMPTY_MESSAGE_BYTES = b""
    def __init__(self, port, letters=string.ascii_letters, hashh="", length=5):
        if length <= 0:
            raise ValueError("Password length must be positive")

        if not letters:
            raise ValueError("Character set cannot be empty")

        self.port = port
        self.server_socket = socket.socket()
        self.server_socket.bind(('', port))
        self.server_socket.listen()
        print(f"server is listening on port: {port}")

        self.clients: list[socket.socket] = []
        self.workless_clients: set[socket.socket] = set()
        self.letters = letters
        self.counter = 0
        self.hashh = hashh
        self.length = length #Password Length
        self.packets = 25
        self.message_queue = deque()
        self.first = 0
        self.client_message_cache: dict[socket.socket, bytes] = {}
        self.EMPTY_MESSAGE_BYTES = json.dumps(self.create_message_dict("", 0, "", 0, 0)).encode()

        self.result = ""
        print(f"total password combinations: {self.total_combinations()}")

    def run(self) -> str:        
        while True:
            readable, _, _ = select.select([self.server_socket] + self.clients, [], [])
            for sock in readable:
                if sock is self.server_socket:
                    self.accept_client()
                else:
                    self.handle_client_message(sock)

                if self.result:
                    return self.return_result()

            self.put_clients_to_work()

            if self.is_finished():
                return self.return_result()

    def return_result(self) -> str:
        for s in list(self.clients):
            self.remove_client(s)
        
        self.server_socket.close()
        return self.result
            
    def accept_client(self):
        client_socket, address = self.server_socket.accept()
        self.clients.append(client_socket)
        self.workless_clients.add(client_socket)
        print(get_pretty_address(address) + " Connected")

    def handle_client_message(self, client_socket: socket.socket):
        try:
            rcv = client_socket.recv(1024)

            if not rcv:
                self.remove_client(client_socket)
                return
            
            cache = self.client_message_cache.get(client_socket)

            if cache is None:
                self.remove_client(client_socket)
                return

            client_result_dict: dict = json.loads(rcv)
            if not isinstance(client_result_dict, dict):
                self.remove_client(client_socket)
                return
            if "result" not in client_result_dict:
                self.remove_client(client_socket)
                return
            
            client_result = client_result_dict.get("result", "")

            if not isinstance(client_result, str):
                self.remove_client(client_socket)
                return

            if client_result:
                self.result = client_result

            self.client_message_cache.pop(client_socket)

            self.workless_clients.add(client_socket)
        except (OSError, json.JSONDecodeError, UnicodeDecodeError):
            self.remove_client(client_socket)

    def put_clients_to_work(self):
        if self.result:
            return

        for client_socket in list(self.workless_clients): # we wrap the set so we can call self.workless_clients.remove(client_socket)
            message = self.create_message()
            if message == self.EMPTY_MESSAGE_BYTES:
                continue
            
            try:
                client_socket.sendall(message)

                self.log_message(message, client_socket)

                self.client_message_cache[client_socket] = message
                self.workless_clients.remove(client_socket)
            except OSError:
                self.message_queue.appendleft(message)
                self.remove_client(client_socket)

    def remove_client(self, client_socket: socket.socket):
        self.workless_clients.discard(client_socket)
        if client_socket not in self.clients:
            return
    
        try:
            self.add_removed_client_packet_to_queue(client_socket)
        finally:
            self.clients.remove(client_socket)
            try:
                print(get_pretty_ip(client_socket) + " has been disconnected")
            except OSError:
                print("Client has been disconnected")
            client_socket.close()


    def add_removed_client_packet_to_queue(self, client_socket):
        message = self.client_message_cache.pop(client_socket, None)

        if message is None:
            return

        self.message_queue.appendleft(message)


    def total_combinations(self) -> int:
        return len(self.letters) ** self.length

    def calculate_chunk_size(self) -> int:
        if not self.clients:
            return 0
        total_workers = len(self.clients) * self.packets
        return max(1, self.total_combinations() // total_workers)

    def create_message(self) -> bytes:
        if self.message_queue:
            message = self.message_queue.popleft() # check unrecieved messages(these are bytes so we return early)
            return message
        else:
            total = self.total_combinations()
            if self.first >= total:
                return self.EMPTY_MESSAGE_BYTES

            chunk_size = self.calculate_chunk_size()
            if chunk_size == 0:
                return self.EMPTY_MESSAGE_BYTES

            end_index = min(self.first + chunk_size - 1, total - 1)
            message = self.create_message_dict(
                self.letters, self.length, self.hashh,
                self.first, end_index
            )
            self.first = end_index + 1

        return json.dumps(message).encode()

    def is_finished(self) -> bool:
        return (
            self.first >= self.total_combinations()
            and not self.message_queue
            and not self.client_message_cache
        )

    @staticmethod
    def log_message(message, client_socket):
        message_dict = json.loads(message.decode())
        start = message_dict["first"]
        end = message_dict["last"]
        print(f"sent {get_pretty_ip(client_socket)} range [{start}, {end}]")

    @staticmethod
    def create_message_dict(chars, length: int, hashh: str, first: int, last: int):
        return { "chars": chars, "length": length, "hash": hashh, "first": first, "last": last }


def get_pretty_ip(s: socket.socket):
    return get_pretty_address(s.getpeername())
def get_pretty_address(address):
    return f"{address[0]}:{address[1]}"



PORT = 11368
if __name__ == "__main__":
    password = 'edca'
    letters='axvwds"'
    from hashlib import md5
    hashh = md5(password.encode()).hexdigest()
    print(ChatServer(PORT, letters, hashh, len(password)).run())

