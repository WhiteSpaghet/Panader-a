from multiprocessing import Process, Array, Value
import time
import ctypes
import random

class BakeryLock:
    def __init__(self, n):
        self.n = n
        self.choosing = Array(ctypes.c_bool, [False] * n)  # Shared array of booleans
        self.number = Array(ctypes.c_long, [0] * n)       # Shared array of long integers
        self.state = Array(ctypes.c_char, b'_' * n)  # Shared array for state

    def update_state(self, process_id, new_state):
        self.state[process_id] = new_state.encode()
        
    def lock(self, process_id):
        self.update_state(process_id, 'R')  # R for requesting
        # Step 1: Doorway - Choosing a number
        self.choosing[process_id] = True
        time.sleep(random.uniform(0, 0.1)) # Introducing a delay to simulate non-atomic write
        self.number[process_id] = max(self.number) + 1
        time.sleep(random.uniform(0, 0.1)) # Simulate non-atomic read with delay
        self.choosing[process_id] = False

        # Step 2: Wait for the turn
        for other_id in range(self.n):
            while self.choosing[other_id]:
                pass  # Busy wait
            while self.number[other_id] != 0 and (self.number[other_id], other_id) < (self.number[process_id], process_id):
                pass  # Busy wait
        self.update_state(process_id, 'C')  # C for in critical section            

    def unlock(self, process_id):
        self.update_state(process_id, '_')  # _ for not in critical section        
        self.number[process_id] = 0

def critical_section(shared_counter, process_id):
    # Critical section
    old_value = shared_counter.value
    new_value = old_value + 1
    shared_counter.value = new_value

    # Simulate some work
    print(f"Process {process_id} is working...")
    time.sleep(random.random())
    print(f"Process {process_id} finished working!")

    # Validate no other process has entered the critical section
    assert shared_counter.value == new_value, "Mutual exclusion violated"

def process_function(lock, shared_counter, process_id, iterations):
    for _ in range(iterations):
        lock.lock(process_id)
        print(generate_ascii_art(lock))  # Print ASCII art when entering critical section
        critical_section(shared_counter, process_id)
        lock.unlock(process_id)
        print(generate_ascii_art(lock))  # Print ASCII art when leaving critical section
        time.sleep(0.5)  # Small delay between iterations
        
def generate_ascii_art(lock):
    state_symbols = {b'R': 'Requesting', b'C': 'In Critical Section', b'_': 'Waiting'}
    ascii_art = "\nSystem State:\n"
    for i in range(lock.n):
        ascii_art += f"Process {i}: {state_symbols[lock.state[i]]}\n"
    return ascii_art        

def main():
    num_processes = 5
    iterations_per_process = 10
    lock = BakeryLock(num_processes)
    shared_counter = Value('i', 0)  # Shared integer counter
    processes = []

    for process_id in range(num_processes):
        process = Process(target=process_function, args=(lock, shared_counter, process_id, iterations_per_process))
        processes.append(process)
        process.start()

    for process in processes:
        process.join()
        
    print(generate_ascii_art(lock))
    print(f"Final counter value: {shared_counter.value}")
    assert shared_counter.value == num_processes * iterations_per_process, "Final counter value does not match expected"

if __name__ == "__main__":
    main()