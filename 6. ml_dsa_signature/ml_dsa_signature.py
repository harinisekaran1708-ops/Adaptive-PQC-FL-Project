from pqcrypto.sign.ml_dsa_44 import keygen as keygen_44
from pqcrypto.sign.ml_dsa_44 import sign as sign_44
from pqcrypto.sign.ml_dsa_44 import verify as verify_44

from pqcrypto.sign.ml_dsa_65 import keygen as keygen_65
from pqcrypto.sign.ml_dsa_65 import sign as sign_65
from pqcrypto.sign.ml_dsa_65 import verify as verify_65

from pqcrypto.sign.ml_dsa_87 import keygen as keygen_87
from pqcrypto.sign.ml_dsa_87 import sign as sign_87
from pqcrypto.sign.ml_dsa_87 import verify as verify_87


def get_configuration(profile):

    if profile == "RESOURCE_EFFICIENT_PROFILE":
        return {
            "algorithm": "ML-DSA-44",
            "keygen": keygen_44,
            "sign": sign_44,
            "verify": verify_44
        }

    elif profile == "BALANCED_PROFILE":
        return {
            "algorithm": "ML-DSA-65",
            "keygen": keygen_65,
            "sign": sign_65,
            "verify": verify_65
        }

    elif profile == "HIGH_SECURITY_PROFILE":
        return {
            "algorithm": "ML-DSA-87",
            "keygen": keygen_87,
            "sign": sign_87,
            "verify": verify_87
        }

    else:
        raise ValueError("Invalid PQC profile")


def run_ml_dsa(profile, model_update):

    config = get_configuration(profile)

    algorithm = config["algorithm"]
    keygen = config["keygen"]
    sign = config["sign"]
    verify = config["verify"]

    print("\n===== MODULE 6: ML-DSA DIGITAL SIGNATURE =====")
    print(f"Selected Profile: {profile}")
    print(f"Selected Algorithm: {algorithm}")

    print("\nGenerating ML-DSA key pair...")

    public_key, private_key = keygen()

    print("Public Key Generated: SUCCESS")
    print("Private Key Generated: SUCCESS")

    print("\nSigning model update...")

    signature = sign(private_key, model_update)

    print("Digital Signature Generated: SUCCESS")

    print("\nVerifying digital signature...")

    try:
        verify(public_key, model_update, signature)
        verification = True
        print("Signature Verification: TRUE")
        print("Model Update Authentication: SUCCESS")
        print("Model Update Integrity: VERIFIED")
    except Exception:
        verification = False
        print("Signature Verification: FALSE")
        print("Model Update Authentication: FAILED")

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