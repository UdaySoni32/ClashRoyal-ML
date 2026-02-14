
import time
import numpy as np
from clash_royale_env.envs.core import ClashCoreEnv

def benchmark_core_env(steps=10000):
    print(f"Benchmarking Core Environment for {steps} steps...")
    
    env = ClashCoreEnv()
    env.reset()
    
    start_time = time.time()
    
    for i in range(steps):
        # Generate random actions occasionally to simulate load
        # P1 Action
        a1 = None
        if i % 100 == 0: # Play card every 100 ticks (5s)
             a1 = (0, 3.5, 10.0) # Play card 0 at left bridge
             
        # P2 Action
        a2 = None
        if i % 150 == 0:
             a2 = (0, 14.5, 22.0) # Play card 0 at right bridge (top)
             
        env.step(a1, a2)
        
        # Reset if done (unlikely in 10k steps unless king kill, but handle it)
        if env.winner is not None:
            env.reset()
            
    end_time = time.time()
    duration = end_time - start_time
    tps = steps / duration
    
    print(f"Total Time: {duration:.4f}s")
    print(f"TPS (Ticks Per Second): {tps:.2f}")
    
    return tps

if __name__ == "__main__":
    tps = benchmark_core_env(20000)
    if tps < 1000:
        print("WARNING: Performance is below target (1000 TPS)!")
        exit(1)
    else:
        print("SUCCESS: Performance > 1000 TPS.")
