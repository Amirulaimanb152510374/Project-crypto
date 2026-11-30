
import socket
import struct

# Server configuration
HOST = "127.0.0.1"
PORT = 5000

MAX_MESSAGE_SIZE = 1024 * 1024


def receive_exact(conn, size, allow_clean_eof=False):
    """
    Receive exactly the requested number of bytes.
    """

    data = bytearray()

    while len(data) < size:

        chunk = conn.recv(size - len(data))

        if not chunk:
            if allow_clean_eof and not data:
                return None

            raise ConnectionError("Server disconnected unexpectedly")

        data.extend(chunk)

    return bytes(data)


def receive_frame(conn):
    """
    Receive:
    [4-byte length][message data]
    """

    # Receive 4-byte header
    header = receive_exact(conn, 4, allow_clean_eof=True)

    if header is None:
        return None

    # Extract message length
    message_length = struct.unpack("!I", header)[0]

    if message_length > MAX_MESSAGE_SIZE:
        raise ValueError("Response is too large")

    # Receive actual response
    response = receive_exact(conn, message_length)

    return response


def send_frame(conn, message):
    """
    Send message using 4-byte length framing.
    """

    if len(message) > MAX_MESSAGE_SIZE:
        raise ValueError("Message is too large")

    # Create 4-byte length header
    header = struct.pack("!I", len(message))

    # Send header + message
    conn.sendall(header + message)


def main():

    try:
        # Create TCP socket and connect to server
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:

            client.connect((HOST, PORT))

            print(f"Connected to server {HOST}:{PORT}")
            print("Type :quit to exit.")
            print("--------------------------------")

            while True:

                # Get message from user
                message = input("You: ")

                if message == ":quit":
                    print("Disconnecting...")
                    break

                # Convert text into bytes
                data = message.encode("utf-8")

                # Send message to server
                send_frame(client, data)

                # Receive server response
                response = receive_frame(client)

                if response is None:
                    print("Server disconnected")
                    break

                # Display server response
                print("Server:", response.decode("utf-8"))

    except (OSError, ConnectionError, ValueError) as error:
        print(f"Client error: {error}")


if __name__ == "__main__":
    main()
