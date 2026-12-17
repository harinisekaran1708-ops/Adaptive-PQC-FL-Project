import os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives import hashes

from ml_kem_security import run_ml_kem
from ml_dsa_signature import run_ml_dsa
from ml_dsa_signature import get_configuration


def derive_encryption_key(shared_secret):

    hkdf = HKDF(
        algorithm=hashes.SHA256(),
        length=32,
        salt=None,
        info=b"Adaptive-PQC-FL-AES-Key"
    )

    return hkdf.derive(shared_secret)


def run_secure_transmission(profile, model_update):

    print("\n===== MODULE 7: SECURE MODEL UPDATE TRANSMISSION =====")

    # ML-KEM
    kem_result = run_ml_kem(profile)

    if not kem_result["success"]:
        raise RuntimeError("ML-KEM key establishment failed")

    shared_secret = kem_result["shared_secret"]

    # ML-DSA
    dsa_result = run_ml_dsa(
        profile,
        model_update
    )

    if not dsa_result["verification"]:
        raise RuntimeError("ML-DSA signature verification failed")

    signature = dsa_result["signature"]

    # Derive AES key from ML-KEM shared secret
    encryption_key = derive_encryption_key(shared_secret)

    # AES-GCM encryption
    aes = AESGCM(encryption_key)
    nonce = os.urandom(12)

    encrypted_data = aes.encrypt(
        nonce,
        model_update + signature,
        None
    )

    print("Model Update Encrypted: SUCCESS")
    print("Secure Model Update Transmitted: SUCCESS")

    # AES-GCM decryption
    decrypted_data = aes.decrypt(
        nonce,
        encrypted_data,
        None
    )

    received_model_update = decrypted_data[:-len(signature)]
    received_signature = decrypted_data[-len(signature):]

    # ML-DSA verification
    dsa_config = get_configuration(profile)

    try:

        dsa_config["verify"](
            dsa_result["public_key"],
            received_model_update,
            received_signature
        )

        signature_verified = True

    except Exception:

        signature_verified = False

    integrity_verified = (
        received_model_update == model_update
        and signature_verified
    )

    if integrity_verified:

        print("Model Update Integrity: VERIFIED")
        print("Secure Transmission: SUCCESS")

    else:

        print("Model Update Integrity: FAILED")
        print("Secure Transmission: FAILED")

    return {
        "encryption": "SUCCESS",
        "transmission": "SUCCESS",
        "decryption": "SUCCESS",
        "signature_verification": signature_verified,
        "integrity": integrity_verified,
        "algorithm_kem": kem_result["algorithm"],
        "algorithm_dsa": dsa_result["algorithm"],
        "received_model_update": received_model_update
    }


if __name__ == "__main__":

    profile = "BALANCED_PROFILE"

    model_update = b"Test Federated Learning Model Update"

    run_secure_transmission(
        profile,
        model_update
    )