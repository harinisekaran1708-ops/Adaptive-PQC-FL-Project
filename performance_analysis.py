import time
import psutil
import pickle
import torch

from model import SimpleModel
from hardware_monitor import get_hardware_info
from hardware_classifier import classify_hardware
from adaptive_pqc_selector import select_pqc_configuration
from ml_kem_security import run_ml_kem
from ml_dsa_signature import run_ml_dsa
from secure_model_transmission import run_secure_transmission


def get_system_usage():
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()

    return {
        "cpu_usage": cpu_usage,
        "ram_usage": memory.percent,
        "available_ram": memory.available / (1024 ** 3)
    }


def measure_ml_kem(profile):
    start_time = time.perf_counter()

    result = run_ml_kem(profile)

    end_time = time.perf_counter()

    return {
        "time": end_time - start_time,
        "result": result
    }


def measure_ml_dsa(profile, model_update):
    start_time = time.perf_counter()

    result = run_ml_dsa(profile, model_update)

    end_time = time.perf_counter()

    return {
        "time": end_time - start_time,
        "result": result
    }


def measure_secure_transmission(profile, model_update):
    start_time = time.perf_counter()

    result = run_secure_transmission(
        profile,
        model_update
    )

    end_time = time.perf_counter()

    return {
        "time": end_time - start_time,
        "result": result
    }


def measure_local_processing():
    model = SimpleModel()

    X = torch.randn(80, 10)
    y = torch.randint(0, 2, (80,))

    optimizer = torch.optim.SGD(
        model.parameters(),
        lr=0.01
    )

    loss_function = torch.nn.CrossEntropyLoss()

    start_time = time.perf_counter()

    model.train()

    for _ in range(3):
        optimizer.zero_grad()

        output = model(X)

        loss = loss_function(output, y)

        loss.backward()

        optimizer.step()

    end_time = time.perf_counter()

    return end_time - start_time


def run_performance_analysis():

    print("\n==========================================")
    print(" MODULE 9: PERFORMANCE ANALYSIS")
    print("==========================================")

    print("\n----- HARDWARE INFORMATION -----")

    hardware_info = get_hardware_info()

    hardware_level = classify_hardware(
        hardware_info
    )

    pqc_config = select_pqc_configuration(
        hardware_level
    )

    profile = pqc_config["profile"]

    print(f"CPU Cores       : {hardware_info['cpu_cores']}")
    print(f"CPU Usage       : {hardware_info['cpu_usage']:.2f}%")
    print(f"Total RAM       : {hardware_info['total_ram']:.2f} GB")
    print(f"Available RAM   : {hardware_info['available_ram']:.2f} GB")
    print(f"RAM Usage       : {hardware_info['ram_usage']:.2f}%")

    print("\n----- ADAPTIVE PQC CONFIGURATION -----")

    print(f"Hardware Level  : {hardware_level}")
    print(f"PQC Profile     : {profile}")
    print(f"ML-KEM          : {pqc_config.get('ml_kem', 'Selected by profile')}")
    print(f"ML-DSA          : {pqc_config.get('ml_dsa', 'Selected by profile')}")

    model = SimpleModel()

    model_parameters = [
        value.detach().cpu().numpy()
        for value in model.state_dict().values()
    ]

    model_update = pickle.dumps(
        model_parameters
    )

    print("\n----- LOCAL TRAINING PERFORMANCE -----")

    training_time = measure_local_processing()

    print(
        f"Local Training Time : {training_time:.6f} seconds"
    )

    print("\n----- ML-KEM PERFORMANCE -----")

    kem_start = time.perf_counter()

    kem_result = run_ml_kem(profile)

    kem_end = time.perf_counter()

    kem_time = kem_end - kem_start

    print(
        f"ML-KEM Execution Time : {kem_time:.6f} seconds"
    )

    print("\n----- ML-DSA PERFORMANCE -----")

    dsa_start = time.perf_counter()

    dsa_result = run_ml_dsa(
        profile,
        model_update
    )

    dsa_end = time.perf_counter()

    dsa_time = dsa_end - dsa_start

    print(
        f"ML-DSA Execution Time : {dsa_time:.6f} seconds"
    )

    print("\n----- SECURE TRANSMISSION PERFORMANCE -----")

    transmission_start = time.perf_counter()

    transmission_result = run_secure_transmission(
        profile,
        model_update
    )

    transmission_end = time.perf_counter()

    transmission_time = (
        transmission_end - transmission_start
    )

    print(
        f"Secure Transmission Time : "
        f"{transmission_time:.6f} seconds"
    )

    print("\n----- CURRENT SYSTEM USAGE -----")

    system_usage = get_system_usage()

    print(
        f"CPU Usage       : "
        f"{system_usage['cpu_usage']:.2f}%"
    )

    print(
        f"RAM Usage       : "
        f"{system_usage['ram_usage']:.2f}%"
    )

    print(
        f"Available RAM   : "
        f"{system_usage['available_ram']:.2f} GB"
    )

    print("\n----- PERFORMANCE SUMMARY -----")

    print(
        f"Local Training       : "
        f"{training_time:.6f} sec"
    )

    print(
        f"ML-KEM               : "
        f"{kem_time:.6f} sec"
    )

    print(
        f"ML-DSA               : "
        f"{dsa_time:.6f} sec"
    )

    print(
        f"Secure Transmission  : "
        f"{transmission_time:.6f} sec"
    )

    print(
        f"CPU Usage            : "
        f"{system_usage['cpu_usage']:.2f}%"
    )

    print(
        f"RAM Usage            : "
        f"{system_usage['ram_usage']:.2f}%"
    )

    print("\n----- SECURITY STATUS -----")

    if transmission_result["integrity"]:
        print("Model Update Integrity : VERIFIED")
        print("Secure Transmission    : SUCCESS")
    else:
        print("Model Update Integrity : FAILED")
        print("Secure Transmission    : FAILED")

    print("\n----- PERFORMANCE STATUS -----")

    total_pqc_time = (
        kem_time +
        dsa_time +
        transmission_time
    )

    print(
        f"Total PQC Processing Time : "
        f"{total_pqc_time:.6f} seconds"
    )

    if transmission_result["integrity"]:
        print("Performance Analysis : COMPLETED")
    else:
        print("Performance Analysis : FAILED")

    print("\n==========================================")
    print(" MODULE 9 COMPLETED SUCCESSFULLY")
    print("==========================================")


if __name__ == "__main__":
    run_performance_analysis()