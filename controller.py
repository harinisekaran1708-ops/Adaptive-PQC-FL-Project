from hardware_monitor import get_hardware_info
from hardware_classifier import classify_hardware
from adaptive_pqc_selector import select_pqc_configuration

def get_hardware_details():
    hardware_info = get_hardware_info()
    hardware_level = classify_hardware(hardware_info)
    pqc_config = select_pqc_configuration(hardware_level)

    return {
        "hardware": hardware_info,
        "hardware_level": hardware_level,
        "pqc_configuration": pqc_config
    }

def get_pqc_details():
    hardware_info = get_hardware_info()
    hardware_level = classify_hardware(hardware_info)
    pqc_config = select_pqc_configuration(hardware_level)

    return {
        "hardware_level": hardware_level,
        "pqc_configuration": pqc_config
    }

def get_system_details():
    hardware_info = get_hardware_info()
    hardware_level = classify_hardware(hardware_info)
    pqc_config = select_pqc_configuration(hardware_level)

    return {
        "system_status": "RUNNING",
        "hardware": hardware_info,
        "hardware_level": hardware_level,
        "pqc_profile": pqc_config["profile"],
        "pqc_configuration": pqc_config
    }

if __name__ == "__main__":
    print("===== CONTROLLER TEST =====")

    result = get_system_details()

    print("\nSystem Status:", result["system_status"])
    print("CPU Cores:", result["hardware"]["cpu_cores"])
    print("CPU Usage:", result["hardware"]["cpu_usage"])
    print("Total RAM:", round(result["hardware"]["total_ram"], 2), "GB")
    print("Available RAM:", round(result["hardware"]["available_ram"], 2), "GB")
    print("Hardware Level:", result["hardware_level"])
    print("PQC Profile:", result["pqc_profile"])
    print("PQC Configuration:", result["pqc_configuration"])

    print("\nController Test Completed Successfully")