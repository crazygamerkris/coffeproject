import time
import sys

def spam_hi():
    while True:
        sys.stdout.write("hi\n")
        sys.stdout.flush()
        time.sleep(0.1)

if __name__ == "__main__":
    spam_hi()

