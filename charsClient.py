import socket
import threading
import json
from hashlib import md5


def convert_to_array(n: int, base: int, length: int) -> list[int]:
    ar = [0] * length # generate and empty array
    i = length - 1 # start from the last index
    while n > 0: # loop until n is 0
        ar[i] = n % base # find the modulo of the number with the base
        n //= base # divide the number by the base(like dividing by 10 in decimal)
        i -= 1 # fill the next digit
    return ar


def generate_password_from_ar(ar: list[int], chars: list[str]) -> str:
    pas = ""
    for i in ar:
        pas += chars[i]
    return pas


def next_pass_ar(ar: list[int], base: int):
    i = len(ar) - 1 
    while i >= 0: # reverse for loop
        ar[i] += 1
        # if the cell overloads, set it to 0 and continue to the next higher level cell
        if ar[i] < base: 
            return
        ar[i] = 0
        i -= 1


def crack_md5(start: int, end: int, possible_chars: list[str], length: int, TargetHash: str):
    base = len(possible_chars)
    ar = convert_to_array(start, base, length)

    for _ in range(start, end + 1): # end+1 because the server's range is inclusive
        st = generate_password_from_ar(ar, possible_chars) # convert the base x number to a password
        if md5(st.encode()).hexdigest() == TargetHash:
            return st
        next_pass_ar(ar, base)
    return None


class Client:
    def __init__(self, serverIP, serverPORT):
        self.socket = socket.socket()
        self.socket.connect((serverIP, serverPORT))
        self.res = None

    def receive_task(self) -> bool:
        raw = self.socket.recv(1024)
        if not raw:                       # empty recv means the server closed the connection
            return False
        message = json.loads(raw)
        self.alphabet = message["chars"]
        self.len = message["length"]
        self.Hash = message["hash"]
        self.start = message["first"]
        self.end = message["last"]
        return True

    def send_result(self, result: str):
        message = json.dumps({"result": result})
        self.socket.sendall(message.encode())

    def crack_and_send(self):
        self.res = crack_md5(self.start, self.end, self.alphabet, self.len, self.Hash)
        self.send_result(self.res if self.res is not None else "")

    def run(self):
        while True:
            got_task = self.receive_task()
            if not got_task:
                break
            worker = threading.Thread(target=self.crack_and_send)
            worker.start()
            worker.join()
        self.socket.close()


SERVER_IP = "127.0.0.1"
SERVER_PORT = 11368

if __name__ == "__main__":
    client = Client(SERVER_IP, SERVER_PORT)
    client.run()
    print("Client finished. This client's result:", client.res)
