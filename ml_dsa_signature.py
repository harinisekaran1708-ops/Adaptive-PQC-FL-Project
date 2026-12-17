
from dilithium_py.ml_dsa import (
    ML_DSA_44,
    ML_DSA_65,
    ML_DSA_87
)


def get_configuration(profile):

    if profile == "RESOURCE_EFFICIENT_PROFILE":
        return {
            "algorithm": "ML-DSA-44",
            "dsa": ML_DSA_44
        }

    elif profile == "BALANCED_PROFILE":
        return {
            "algorithm": "ML-DSA-65",
            "dsa": ML_DSA_65
        }

    elif profile == "HIGH_SECURITY_PROFILE":
        return {
            "algorithm": "ML-DSA-87",
            "dsa": ML_DSA_87
        }

    else:
        raise ValueError("Invalid PQC profile")


def run_ml_dsa(profile, model_update):

    config = get_configuration(profile)

    dsa = config["dsa"]
    algorithm = config["algorithm"]

    print("\n===== MODULE 6: ML-DSA DIGITAL SIGNATURE =====")
    print("Selected Profile:", profile)
    print("Selected Algorithm:", algorithm)

    print("\nGenerating ML-DSA key pair...")

    public_key, private_key = dsa.keygen()

    print("Public Key Generated: SUCCESS")
    print("Private Key Generated: SUCCESS")

    print("\nSigning model update...")

    signature = dsa.sign(private_key, model_update)

    print("Digital Signature Generated: SUCCESS")

    print("\nVerifying digital signature...")

    try:
        verification = dsa.verify(
            public_key,
            model_update,
            signature
        )

        if verification:
            print("Signature Verification: TRUE")
            print("Model Update Authentication: SUCCESS")
            print("Model Update Integrity: VERIFIED")
        else:
            print("Signature Verification: FALSE")
            print("Model Update Authentication: FAILED")

    except Exception as error:
        verification = False
        print("Signature Verification: FALSE")
        print("Verification Error:", error)

    return {
        "algorithm": algorithm,
        "public_key": public_key,
        "private_key": private_key,
        "signature": signature,
        "verification": verification
    }


if __name__ == "__main__":

    profile = "BALANCED_PROFILE"
    model_update = b"Federated Learning Model Update"

    run_ml_dsa(profile, model_update)
