from utilities.pyav import getCUDADevices, getGPUDevices

# ==================================================================================================
if __name__ == "__main__":
    print(f"yellow word: {getGPUDevices()} ")
    print(f"CUDA Devices: {getCUDADevices()}")