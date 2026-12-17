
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

    # Step 1: ML-KEM key establishment
    kem_result = run_ml_kem(profile)

    if not kem_result["success"]:
        raise RuntimeError("ML-KEM key establishment failed")

    shared_secret = kem_result["shared_secret"]

    # Step 2: ML-DSA digital signature
    dsa_result = run_ml_dsa(profile, model_update)

    if not dsa_result["verification"]:
        raise RuntimeError("ML-DSA signature verification failed")

    signature = dsa_result["signature"]

    # Step 3: Derive AES encryption key
    encryption_key = derive_encryption_key(shared_secret)

    # Step 4: Encrypt model update and signature
    aes = AESGCM(encryption_key)
    nonce = os.urandom(12)

    encrypted_data = aes.encrypt(
        nonce,
        model_update + signature,
        None
    )

    print("\nModel Update Encrypted: SUCCESS")

    # Step 5: Decrypt model update
    decrypted_data = aes.decrypt(
        nonce,
        encrypted_data,
        None
    )

    received_model_update = decrypted_data[:-len(signature)]
    received_signature = decrypted_data[-len(signature):]

    print("Model Update Decrypted: SUCCESS")

    # Step 6: Verify digital signature
    dsa_config = get_configuration(profile)
    dsa = dsa_config["dsa"]

    try:
        signature_verified = bool(
            dsa.verify(
                dsa_result["public_key"],
                received_model_update,
                received_signature
            )
        )

    except Exception:
        signature_verified = False

    # Step 7: Check integrity
    integrity_verified = (
        received_model_update == model_update
        and signature_verified
    )

    if integrity_verified:
        print("Signature Verification: SUCCESS")
        print("Model Update Integrity: VERIFIED")
        print("Secure Transmission Pipeline: SUCCESS")

    else:
        print("Signature Verification: FAILED")
        print("Model Update Integrity: FAILED")
        print("Secure Transmission Pipeline: FAILED")

    return {
        "encryption": "SUCCESS",
        "transmission": "SUCCESS" if integrity_verified else "FAILED",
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

    result = run_secure_transmission(
        profile,
        model_update
    )
