from fastapi import APIRouter, HTTPException

from controller import (
    get_hardware_details,
    get_pqc_details,
    get_system_details
)

from hardware_monitor import get_hardware_info
from hardware_classifier import classify_hardware
from adaptive_pqc_selector import select_pqc_configuration


router = APIRouter()


@router.get("/")
def home():
    return {
        "project": "Adaptive Post-Quantum Cryptographic Selection for Resource-Constrained Federated Learning",
        "status": "running",
        "message": "Backend API is working successfully"
    }


@router.get("/hardware")
def hardware():
    try:
        return get_hardware_details()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Hardware monitoring failed: {str(e)}"
        )


@router.get("/classification")
def classification():
    try:
        hardware_info = get_hardware_info()
        hardware_level = classify_hardware(hardware_info)

        return {
            "hardware_level": hardware_level,
            "hardware": hardware_info
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Hardware classification failed: {str(e)}"
        )


@router.get("/pqc")
def pqc():
    try:
        return get_pqc_details()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"PQC selection failed: {str(e)}"
        )


@router.get("/system")
def system():
    try:
        return get_system_details()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"System information failed: {str(e)}"
        )


@router.get("/adaptive-selection")
def adaptive_selection():
    try:
        hardware_info = get_hardware_info()
        hardware_level = classify_hardware(hardware_info)
        pqc_config = select_pqc_configuration(hardware_level)

        return {
            "hardware": hardware_info,
            "hardware_level": hardware_level,
            "selected_pqc_profile": pqc_config["profile"],
            "pqc_configuration": pqc_config
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Adaptive PQC selection failed: {str(e)}"
        )


@router.get("/status")
def status():
    try:
        hardware_info = get_hardware_info()
        hardware_level = classify_hardware(hardware_info)
        pqc_config = select_pqc_configuration(hardware_level)

        return {
            "backend": "RUNNING",
            "hardware_monitoring": "ACTIVE",
            "hardware_classification": "ACTIVE",
            "adaptive_pqc_selection": "ACTIVE",
            "hardware_level": hardware_level,
            "pqc_profile": pqc_config["profile"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"System status check failed: {str(e)}"
        )


@router.get("/modules")
def modules():
    return {
        "module_1": "Federated Learning & Model Aggregation",
        "module_2": "Hardware Resource Monitoring",
        "module_3": "Hardware Resource Classification",
        "module_4": "Adaptive PQC Selection",
        "module_5": "ML-KEM Security",
        "module_6": "ML-DSA Authentication",
        "module_7": "Secure Model Update Transmission",
        "module_8": "Performance Analysis",
        "module_9": "Backend API & Controller",
        "module_10": "Frontend Dashboard"
    }