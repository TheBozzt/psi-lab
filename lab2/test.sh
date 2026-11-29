#!/bin/bash

SERVER_IP="172.21.38.10"
PORT="8080"
LOSS_RATES=("0%" "10%" "30%" "50%")

echo "Rozpoczęto test utraty pakietów"

# uruchomienie w trybnie bezczynności
docker compose run -d --name z38_client_test --entrypoint tail client -f /dev/null >/dev/null

for loss in "${LOSS_RATES[@]}"; do
    echo ""
    echo "Test dla straty $loss"

    # czyszczenie regół
    docker exec z38_client_test tc qdisc del dev eth0 root 2>/dev/null

    # dodanie gubienia
    if [ "$loss" != "0%" ]; then
        docker exec z38_client_test tc qdisc add dev eth0 root netem loss "$loss"
    fi

    docker exec z38_client_test python -u ./client.py "$SERVER_IP" "$PORT"
done

docker rm -f z38_client_test >/dev/null
echo ""
echo "Testy zakończone"