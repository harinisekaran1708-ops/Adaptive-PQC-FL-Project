import psutil

def get_hardware_info():
    cpu_cores = psutil.cpu_count(logical=True)
    cpu_usage = psutil.cpu_percent(interval=1)

    total_ram = psutil.virtual_memory().total / (1024 ** 3)
    available_ram = psutil.virtual_memory().available / (1024 ** 3)
    ram_usage = psutil.virtual_memory().percent

    return {
        "cpu_cores": cpu_cores,
        "cpu_usage": cpu_usage,
        "total_ram": total_ram,
        "available_ram": available_ram,
        "ram_usage": ram_usage
    }


if __name__ == "__main__":
    info = get_hardware_info()

    print("HARDWARE RESOURCE MONITORING")
    print("-----------------------------")
    print(f"CPU Cores       : {info['cpu_cores']}")
    print(f"CPU Usage       : {info['cpu_usage']:.2f}%")
    print(f"Total RAM       : {info['total_ram']:.2f} GB")
    print(f"Available RAM   : {info['available_ram']:.2f} GB")
    print(f"RAM Usage       : {info['ram_usage']:.2f}%")