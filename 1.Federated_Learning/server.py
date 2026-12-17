import flwr as fl
def main():
    print("Starting Flower Server...")
    strategy = fl.server.strategy.FedAvg(
        min_available_clients=3,
        min_fit_clients=3,
        min_evaluate_clients=3,
    )
    fl.server.start_server(
        server_address="127.0.0.1:8080",
        config=fl.server.ServerConfig(num_rounds=3),
        strategy=strategy,
    )
if __name__ == "__main__":
    main()