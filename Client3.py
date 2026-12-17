import pickle

import flwr as fl
import torch

from model import SimpleModel
from client_data import prepare_client_data

from hardware_monitor import get_hardware_info
from hardware_classifier import classify_hardware
from adaptive_pqc_selector import select_pqc_configuration
from secure_model_transmission import run_secure_transmission


DATASET = "patients_data_with_alerts.xlsx"


class HospitalClient(fl.client.NumPyClient):

    def __init__(self):

        self.model = SimpleModel()

        self.trainloader = prepare_client_data(
            DATASET,
            "HOSPITAL C / CLIENT 3"
        )

        hardware_info = get_hardware_info()

        self.hardware_level = classify_hardware(
            hardware_info
        )

        self.pqc_config = select_pqc_configuration(
            self.hardware_level
        )

        print("\n==========================================")
        print("HOSPITAL C CONFIGURATION")
        print("==========================================")

        print(
            "Hardware Level:",
            self.hardware_level
        )

        print(
            "PQC Profile:",
            self.pqc_config["profile"]
        )

    def get_parameters(self, config):

        return [
            value.detach().cpu().numpy()
            for value in self.model.state_dict().values()
        ]

    def set_parameters(self, parameters):

        keys = self.model.state_dict().keys()

        state_dict = {
            key: torch.tensor(value)
            for key, value in zip(
                keys,
                parameters
            )
        }

        self.model.load_state_dict(
            state_dict,
            strict=True
        )

    def fit(self, parameters, config):

        self.set_parameters(
            parameters
        )

        optimizer = torch.optim.SGD(
            self.model.parameters(),
            lr=0.01
        )

        loss_function = (
            torch.nn.CrossEntropyLoss()
        )

        self.model.train()

        total_loss = 0.0
        batches = 0

        for X, y in self.trainloader:

            optimizer.zero_grad()

            output = self.model(X)

            loss = loss_function(
                output,
                y
            )

            loss.backward()

            optimizer.step()

            total_loss += loss.item()
            batches += 1

        average_loss = (
            total_loss / batches
            if batches > 0
            else 0.0
        )

        print(
            "\nHospital C: Local training completed"
        )

        print(
            "Training loss:",
            round(average_loss, 6)
        )

        updated_parameters = (
            self.get_parameters({})
        )

        model_update = pickle.dumps(
            updated_parameters
        )

        security_result = (
            run_secure_transmission(
                self.pqc_config["profile"],
                model_update
            )
        )

        if not security_result["integrity"]:

            raise RuntimeError(
                "Secure model transmission failed"
            )

        print(
            "Hospital C: Secure model update verified"
        )

        return (
            updated_parameters,
            len(self.trainloader.dataset),
            {
                "hardware_level":
                    self.hardware_level,

                "pqc_profile":
                    self.pqc_config["profile"],

                "ml_kem":
                    security_result[
                        "algorithm_kem"
                    ],

                "ml_dsa":
                    security_result[
                        "algorithm_dsa"
                    ],

                "secure_transmission":
                    "SUCCESS",

                "training_loss":
                    average_loss
            }
        )

    def evaluate(
        self,
        parameters,
        config
    ):

        self.set_parameters(
            parameters
        )

        self.model.eval()

        correct = 0
        total = 0
        loss_total = 0.0

        loss_function = (
            torch.nn.CrossEntropyLoss()
        )

        with torch.no_grad():

            for X, y in self.trainloader:

                output = self.model(X)

                loss = loss_function(
                    output,
                    y
                )

                loss_total += loss.item()

                predictions = (
                    torch.argmax(
                        output,
                        dim=1
                    )
                )

                correct += (
                    predictions == y
                ).sum().item()

                total += len(y)

        accuracy = (
            correct / total
            if total > 0
            else 0.0
        )

        return (
            loss_total,
            total,
            {
                "accuracy": accuracy
            }
        )


def main():

    client = HospitalClient()

    fl.client.start_numpy_client(
        server_address="127.0.0.1:8080",
        client=client
    )


if __name__ == "__main__":
    main()