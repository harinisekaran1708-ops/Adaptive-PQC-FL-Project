
from kyber_py.ml_kem import (
    ML_KEM_512,
    ML_KEM_768,
    ML_KEM_1024
)


def get_configuration(profile):

    if profile == "RESOURCE_EFFICIENT_PROFILE":
        return {
            "algorithm": "ML-KEM-512",
            "kem": ML_KEM_512
        }

    elif profile == "BALANCED_PROFILE":
        return {
            "algorithm": "ML-KEM-768",
            "kem": ML_KEM_768
        }

    elif profile == "HIGH_SECURITY_PROFILE":
        return {
            "algorithm": "ML-KEM-1024",
            "kem": ML_KEM_1024
        }

    else:
        raise ValueError("Invalid PQC profile")


def run_ml_kem(profile):

    config = get_configuration(profile)

    kem = config["kem"]
    algorithm = config["algorithm"]

    print("\n===== MODULE 5: ML-KEM SECURITY =====")
    print("Selected Profile:", profile)
    print("Selected Algorithm:", algorithm)

    print("\nGenerating ML-KEM key pair...")

    public_key, private_key = kem.keygen()

    print("Public Key Generated: SUCCESS")
    print("Private Key Generated: SUCCESS")

    print("\nPerforming encapsulation...")

    shared_secret, ciphertext = kem.encaps(public_key)

    print("Ciphertext Generated: SUCCESS")
    print("Client Shared Secret Generated: SUCCESS")

    print("\nPerforming decapsulation...")

    recovered_secret = kem.decaps(
        private_key,
        ciphertext
    )

    print("Server Shared Secret Generated: SUCCESS")

    success = shared_secret == recovered_secret

    print("Shared Secret Match:", success)
    print("ML-KEM Key Establishment:",
          "SUCCESS" if success else "FAILED")

    return {
        "algorithm": algorithm,
        "public_key": public_key,
        "private_key": private_key,
        "ciphertext": ciphertext,
        "shared_secret": shared_secret,
        "success": success
    }


if __name__ == "__main__":

    profile = "BALANCED_PROFILE"

    result = run_ml_kem(profile)
