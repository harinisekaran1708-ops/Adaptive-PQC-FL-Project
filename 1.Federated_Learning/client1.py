import flwr as fl
import torch
import pickle
import psutil

from torch.utils.data import DataLoader, TensorDataset
from model import SimpleModel

from hardware_monitor import get_hardware_info
from hardware_classifier import classify_hardware
from adaptive_pqc_selector import select_pqc_configuration
from secure_model_transmission import run_secure_transmission


def create_data():

    X = torch.randn(80, 10)
    y = torch.randint(0, 2, (80,))

    dataset = TensorDataset(X, y)

    return DataLoader(
        dataset,
        batch_size=10,
        shuffle=True
    )


class HospitalClient(fl.client.NumPyClient):

    def __init__(self):

        self.model = SimpleModel()
        self.trainloader = create_data()

        hardware_info = get_hardware_info()

        self.hardware_level = classify_hardware(
            hardware_info
        )

        self.pqc_config = select_pqc_configuration(
            self.hardware_level
        )

        print("\n===== HOSPITAL A CONFIGURATION =====")
        print("Hardware Level:", self.hardware_level)
        print("PQC Profile:", self.pqc_config["profile"])

    def get_parameters(self, config):

        return [
            value.detach().cpu().numpy()
            for value in self.model.state_dict().values()
        ]

    def set_parameters(self, parameters):

        params_dict = zip(
            self.model.state_dict().keys(),
            parameters
        )

        state_dict = {
            key: torch.tensor(value)
            for key, value in params_dict
        }

        self.model.load_state_dict(
            state_dict,
            strict=True
        )

    def fit(self, parameters, config):

        self.set_parameters(parameters)

        optimizer = torch.optim.SGD(
            self.model.parameters(),
            lr=0.01
        )

        loss_function = torch.nn.CrossEntropyLoss()

        self.model.train()

        for X, y in self.trainloader:

            optimizer.zero_grad()

            output = self.model(X)

            loss = loss_function(output, y)

            loss.backward()

            optimizer.step()

        print("Hospital A: Local training completed")

        updated_parameters = self.get_parameters({})

        model_update = pickle.dumps(updated_parameters)

        security_result = run_secure_transmission(
            self.pqc_config["profile"],
            model_update
        )

        if not security_result["integrity"]:
            raise RuntimeError(
                "Secure model transmission failed"
            )

        print("Hospital A: Secure model update verified")

        return (
            updated_parameters,
            80,
            {
                "hardware_level": self.hardware_level,
                "pqc_profile": self.pqc_config["profile"],
                "ml_kem": security_result["algorithm_kem"],
                "ml_dsa": security_result["algorithm_dsa"],
                "secure_transmission": "SUCCESS"
            }
        )

    def evaluate(self, parameters, config):

        self.set_parameters(parameters)

        return 0.0, 80, {}


def main():

    client = HospitalClient()

    fl.client.start_client(
    server_address="127.0.0.1:8080",
    client=client.to_client()
    )


if __name__ == "__main__":
    main()