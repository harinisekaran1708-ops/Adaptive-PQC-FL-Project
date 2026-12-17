import psutil


# -----------------------------------
# GET HARDWARE INFORMATION
# -----------------------------------

def get_hardware_info():

    cpu_cores = psutil.cpu_count(logical=True)

    cpu_usage = psutil.cpu_percent(interval=1)

    memory = psutil.virtual_memory()

    total_ram = memory.total / (1024 ** 3)

    available_ram = memory.available / (1024 ** 3)

    return {
        "cpu_cores": cpu_cores,
        "cpu_usage": cpu_usage,
        "total_ram": total_ram,
        "available_ram": available_ram
    }


# -----------------------------------
# MODULE 3: CLASSIFY HARDWARE
# -----------------------------------

def classify_hardware(info):

    cpu_cores = info["cpu_cores"]
    total_ram = info["total_ram"]
    available_ram = info["available_ram"]

    # HIGH RESOURCE
    if (
        cpu_cores >= 8
        and total_ram >= 12
        and available_ram >= 4
    ):
        return "HIGH"

    # MEDIUM RESOURCE
    elif (
        cpu_cores >= 4
        and total_ram >= 8
    ):
        return "MEDIUM"

    # LOW RESOURCE
    else:
        return "LOW"


# -----------------------------------
# MODULE 4: SELECT PQC PROFILE
# -----------------------------------

def select_pqc_configuration(hardware_level):

    if hardware_level == "HIGH":

        return {
            "profile": "HIGH_SECURITY_PROFILE",
            "description": "High-resource PQC configuration"
        }

    elif hardware_level == "MEDIUM":

        return {
            "profile": "BALANCED_PROFILE",
            "description": "Balanced security and performance configuration"
        }

    else:

        return {
            "profile": "RESOURCE_EFFICIENT_PROFILE",
            "description": "Resource-efficient PQC configuration"
        }


# -----------------------------------
# MAIN PROGRAM
# -----------------------------------

def main():

    print("\n===== ADAPTIVE PQC SELECTOR =====\n")

    # Step 1: Monitor Hardware
    hardware_info = get_hardware_info()

    # Step 2: Classify Hardware
    hardware_level = classify_hardware(hardware_info)

    # Step 3: Select PQC Configuration
    pqc_config = select_pqc_configuration(hardware_level)


    print("----- HARDWARE INFORMATION -----")

    print(f"CPU Cores: {hardware_info['cpu_cores']}")

    print(f"CPU Usage: {hardware_info['cpu_usage']}%")

    print(f"Total RAM: {hardware_info['total_ram']:.2f} GB")

    print(f"Available RAM: {hardware_info['available_ram']:.2f} GB")


    print("\n----- HARDWARE CLASSIFICATION -----")

    print(f"System Level: {hardware_level}")


    print("\n----- SELECTED PQC CONFIGURATION -----")

    print(f"Profile: {pqc_config['profile']}")

    print(f"Description: {pqc_config['description']}")


if __name__ == "__main__":
    main()