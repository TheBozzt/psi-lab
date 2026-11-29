import socket
import sys
import time

HOST = "127.0.0.1"
PORT = 8080
TIMEOUT = 0.5
DATAGRAM_SIZE = 512
NUM_MESSAGES = 10
HEADER_SIZE = 5  # 1B seq + 4B timestamp
PAYLOAD_SIZE = DATAGRAM_SIZE - HEADER_SIZE


def build_datagram(
    seq: int, timestamp: int, message: str
) -> tuple[list[bytearray], int]:
    message_encoded = message.encode("ascii")
    datagrams: list[bytearray] = []

    if not message_encoded:
        datagram = bytearray(DATAGRAM_SIZE)
        datagram[0:1] = seq.to_bytes(length=1, byteorder="big", signed=False)
        datagram[1:5] = timestamp.to_bytes(length=4, byteorder="big", signed=False)
        return [datagram], seq ^ 1

    for offset in range(0, len(message_encoded), PAYLOAD_SIZE):
        chunk = message_encoded[offset : offset + PAYLOAD_SIZE]

        datagram = bytearray(DATAGRAM_SIZE)
        datagram[0] = seq
        datagram[1:5] = timestamp.to_bytes(length=4, byteorder="big", signed=False)
        datagram[HEADER_SIZE : HEADER_SIZE + len(chunk)] = chunk

        datagrams.append(datagram)
        seq ^= 1

    return datagrams, seq


def verify_reply(data: bytes, expected_seq: int, expected_timestamp: int) -> bool:
    if len(data) != 14:
        return False

    seq = data[0]
    timestamp = int.from_bytes(data[1:5], byteorder="big", signed=False)
    status = data[5:]
    return (
        seq == expected_seq
        and timestamp == expected_timestamp
        and status == b"Received\0"
    )


def main() -> None:
    if len(sys.argv) < 3:
        print("No port and/or host given")
        port = PORT
        host = HOST
    else:
        host = sys.argv[1]
        port = int(sys.argv[2])

    print(f"Will connect to {host}:{port}")

    seq = 0
    packets_sent = 0
    retransmissions = 0
    start_time = time.perf_counter()

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect((host, port))
        s.settimeout(TIMEOUT)

        print("Connected")

        for i in range(NUM_MESSAGES):
            timestamp = int(time.time())
            datagrams, next_seq = build_datagram(seq, timestamp, "A" * 1315)

            for j, datagram in enumerate(datagrams):
                seq = datagram[0]

                while True:
                    s.sendall(datagram)
                    try:
                        reply = s.recv(1024)
                        if verify_reply(reply, seq, timestamp):
                            print(
                                f"[OK] Msg {i}, datagram {j + 1}/{len(datagrams)}, {seq=}"
                            )
                            packets_sent += 1
                            break
                    except TimeoutError:
                        retransmissions += 1
                        print(
                            f"[TIMEOUT] Retransmitting msg {i}, datagram {j + 1}, {seq=}"
                        )

            seq = next_seq

    elapsed = time.perf_counter() - start_time
    print("\n--- Test Summary ---")
    print(f"Messages sent:   {NUM_MESSAGES}")
    print(f"Packets sent:    {packets_sent}")
    print(f"Retransmissions: {retransmissions}")
    print(f"Total time:      {elapsed:.3f} s")


if __name__ == "__main__":
    main()
