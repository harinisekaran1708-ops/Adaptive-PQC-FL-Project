import psutil


def get_hardware_info():
    cpu_cores = psutil.cpu_count(logical=True)
    cpu_usage = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    total_ram = memory.total / (1024 ** 3)
    available_ram = memory.available / (1024 ** 3)
    ram_usage = memory.percent

    return {
        "cpu_cores": cpu_cores,
        "cpu_usage": cpu_usage,
        "total_ram": total_ram,
        "available_ram": available_ram,
        "ram_usage": ram_usage
    }


def classify_hardware(info):

    cpu_cores = info["cpu_cores"]
    cpu_usage = info["cpu_usage"]
    total_ram = info["total_ram"]
    available_ram = info["available_ram"]

    # HIGH RESOURCE
    if (
        cpu_cores >= 8
        and total_ram >= 16
        and available_ram >= 4
        and cpu_usage < 70
    ):
        return "HIGH RESOURCE"

    # MEDIUM RESOURCE
    elif (
        cpu_cores >= 4
        and total_ram >= 8
        and available_ram >= 2
        and cpu_usage < 85
    ):
        return "MEDIUM RESOURCE"

    # LOW RESOURCE
    else:
        return "LOW RESOURCE"
def main():
    print("\n----- HARDWARE RESOURCE CLASSIFICATION -----")
    hardware_info = get_hardware_info()
    classification = classify_hardware(hardware_info)
    print(f"CPU Cores: {hardware_info['cpu_cores']}")
    print(f"CPU Usage: {hardware_info['cpu_usage']}%")

    print(f"\nTotal RAM: {hardware_info['total_ram']:.2f} GB")
    print(f"Available RAM: {hardware_info['available_ram']:.2f} GB")
    print(f"RAM Usage: {hardware_info['ram_usage']}%")

    print("\n--------------------------------------------")

    print(f"\nSYSTEM CLASSIFICATION: {classification}")


if __name__ == "__main__":
    main()