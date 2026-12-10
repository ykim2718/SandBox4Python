"""
y, Crypto - AES 1st eval.py, 2017.6.25, 2018.9.20

https://pypi.python.org/pypi/pycrypto
http://blog.dokenzy.com/archives/1997
https://stackoverflow.com/questions/50302827/object-type-class-str-cannot-be-passed-to-c-code-virtual-environment
"""

from Crypto.Cipher import AES
# obj = AES.new('This is a key123', AES.MODE_CBC, 'This is an IV456')
obj = AES.new('This is a key123'.encode(), AES.MODE_CBC, 'This is an IV456'.encode())
message = "The answer is no".encode()
ciphertext = obj.encrypt(message)
print(ciphertext)

obj2 = AES.new('This is a key123'.encode(), AES.MODE_CBC, 'This is an IV456'.encode())
text = obj2.decrypt(ciphertext)
print(text)
