# REFERENCE FILE

from hashlib import md5
import string

def bruteforce(haash: str, pass_length: int, allowed_chars) -> str:
    pass_ar = generate_starting_ar(pass_length)
    latest_check = generate_password_from_ar(pass_ar, allowed_chars)

    chars_length = len(allowed_chars)
    while md5(latest_check.encode()).hexdigest() != haash:
        # print(latest_check)

        # if next_pass_ar(pass_ar, chars_length):
        #    raise Exception("Couldn't Find Password")
        latest_check = generate_password_from_ar(pass_ar, allowed_chars)

    return latest_check

def generate_password_from_ar(ar: list[int], allowed_chars: list[str]) -> str:
    pas = ""
    for i in ar:
        pas += allowed_chars[i]
    return pas

def next_pass_ar(ar: list[int], chars_length: int) -> bool:
    overflow = True
    i = 0
    while overflow:
        overflow = False
        if i == len(ar):
            return True
        ar[i] += 1
        if ar[i] >= chars_length:
            ar[i] = 0
            overflow = True
            i += 1
    return False

def generate_starting_ar(pass_length: int) -> list[int]:
    ar = []
    for _ in range(pass_length):
        ar.append(0)
    return ar

if __name__ == "__main__":
    allowed = string.ascii_lowercase
    pas = ""
    while (len(pas) != 4 or not pas.islower()):
        pas = input("Enter your 4 long - lower letter password: ")
    hsh = md5(pas.encode())
    answer = bruteforce(hsh.hexdigest(), 4, allowed)
    print(f"The password was: {answer}")
    
