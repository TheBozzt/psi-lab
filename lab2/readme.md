# PSI – Zadanie 2B: Niezawodna transmisja UDP

**Bartosz Pietrzak, Wojciech Szozda, Piotr Winiarczyk (Zespół 38)**

Przy testach lokalnych poza serwerem `bigubu` należy jednorazowo utworzyć sieć:

```bash
docker network create --subnet=172.21.38.0/24 z38_network
```

## Uruchomienie i testowanie

1. **Zbudowanie obrazu servera oraz uruchomienie w tle:**

   ```bash
   docker compose up -d --build server
   ```

2. **Uruchomienie testów różnych wartości packet loss:**

   ```bash
   chmod +x test.sh
   ./test.sh
   ```

3. **Zatrzymanie serwera i usunięcie kontenerów po zakończeniu testów:**

   ```bash
   docker compose down
   ```

## Użycie klienta (bezpośrednio)

```bash
./client [adres_IP] [port]
```

- Przy braku argumentów klient łączy się z domyślnym adresem `127.0.0.1` na porcie `8080`.
- Po połączeniu z serverem klient zaczyna wysłanie 2 wiadomości
