# Przykładowy scenariusz użycia

```mermaid
sequenceDiagram
    participant K as Klient
    participant S as Serwer

    K->>S: ClientHello: A
    S->>K: ServerHello: B, timeout

    Note over K,S: Obie strony obliczają to samo S

    rect
        Note over K,S: szyfrowanie + MAC
        K->>S: dane "Hello", seq = 0
        K->>S: EndSession, seq = 1
    end

    K->>S: zamknięcie połączenia TCP
```
