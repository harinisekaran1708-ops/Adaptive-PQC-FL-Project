import torch
from model import SimpleModel


def get_model_parameters(model):
    return [
        parameter.detach().cpu().numpy()
        for parameter in model.state_dict().values()
    ]


def set_model_parameters(model, parameters):

    state_dict = model.state_dict()

    for key, value in zip(state_dict.keys(), parameters):
        state_dict[key] = torch.tensor(value)

    model.load_state_dict(state_dict)


def fedavg(client_parameters, client_samples):

    total_samples = sum(client_samples)

    aggregated_parameters = []

    for parameter_group in zip(*client_parameters):

        weighted_parameter = sum(
            parameter * samples
            for parameter, samples in zip(
                parameter_group,
                client_samples
            )
        ) / total_samples

        aggregated_parameters.append(weighted_parameter)

    return aggregated_parameters


def main():

    print("\n==========================================")
    print(" MODULE 8: FEDERATED AGGREGATION")
    print("==========================================")

    print("\n----- CLIENT MODELS -----")

    hospital_a = SimpleModel()
    hospital_b = SimpleModel()
    hospital_c = SimpleModel()

    print("Hospital A Model: READY")
    print("Hospital B Model: READY")
    print("Hospital C Model: READY")

    print("\n----- CLIENT MODEL UPDATES -----")

    client_parameters = [
        get_model_parameters(hospital_a),
        get_model_parameters(hospital_b),
        get_model_parameters(hospital_c)
    ]

    client_samples = [100, 100, 100]

    print("Hospital A: 100 samples")
    print("Hospital B: 100 samples")
    print("Hospital C: 100 samples")

    print("\n----- FEDERATED AGGREGATION -----")

    print("Performing FedAvg aggregation...")

    global_parameters = fedavg(
        client_parameters,
        client_samples
    )

    print("Federated Aggregation: SUCCESS")

    print("\n----- GLOBAL MODEL -----")

    global_model = SimpleModel()

    set_model_parameters(
        global_model,
        global_parameters
    )

    print("Global Model Updated: SUCCESS")

    print("\n----- GLOBAL MODEL DISTRIBUTION -----")

    set_model_parameters(
        hospital_a,
        global_parameters
    )

    print("Hospital A: Global Model Received ✓")

    set_model_parameters(
        hospital_b,
        global_parameters
    )

    print("Hospital B: Global Model Received ✓")

    set_model_parameters(
        hospital_c,
        global_parameters
    )

    print("Hospital C: Global Model Received ✓")

    print("\n----- FINAL DISTRIBUTION STATUS -----")

    print("Hospital A: UPDATED ✓")
    print("Hospital B: UPDATED ✓")
    print("Hospital C: UPDATED ✓")

    print("\n==========================================")
    print(" MODULE 8 COMPLETED SUCCESSFULLY")
    print("==========================================")


if __name__ == "__main__":
    main()