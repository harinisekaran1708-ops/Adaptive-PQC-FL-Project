import flwr as fl


def weighted_average(metrics):

    total_examples = sum(
        num_examples
        for num_examples, _ in metrics
    )

    if total_examples == 0:
        return {}

    average_loss = sum(
        num_examples * values["training_loss"]
        for num_examples, values in metrics
    ) / total_examples

    return {
        "training_loss": average_loss
    }


def weighted_evaluation(metrics):

    total_examples = sum(
        num_examples
        for num_examples, _ in metrics
    )

    if total_examples == 0:
        return {}

    accuracy = sum(
        num_examples * values["accuracy"]
        for num_examples, values in metrics
    ) / total_examples

    return {
        "accuracy": accuracy
    }


def main():

    print("==========================================")
    print(" STARTING FEDERATED LEARNING SERVER")
    print("==========================================")

    strategy = fl.server.strategy.FedAvg(
        fraction_fit=1.0,
        fraction_evaluate=1.0,
        min_fit_clients=3,
        min_evaluate_clients=3,
        min_available_clients=3,
        fit_metrics_aggregation_fn=weighted_average,
        evaluate_metrics_aggregation_fn=weighted_evaluation
    )

    fl.server.start_server(
        server_address="127.0.0.1:8080",
        config=fl.server.ServerConfig(
            num_rounds=3
        ),
        strategy=strategy
    )


if __name__ == "__main__":
    main()