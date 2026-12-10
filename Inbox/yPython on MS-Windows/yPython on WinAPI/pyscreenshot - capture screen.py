"""
y, pyscreenshot - capture screen.py, 2018.11.9
"""

import pyscreenshot as ImageGrab

if __name__ == '__main__':

    im = ImageGrab.grab()
    im.show()
