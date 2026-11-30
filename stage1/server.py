
import socket
import struct

# Server configuration
HOST = "127.0.0.1"
PORT = 5000

# Maximum message size: 1 MB
MAX_MESSAGE_SIZE = 1024 * 1024


def receive_exact(conn, size, allow_clean_eof=False):
    """
    Receive exactly the requested number of bytes.
    TCP does not guarantee that all bytes arrive at once.
    """
    data = bytearray()

    while len(data) < size:
        chunk = conn.recv(size - len(data))

        if not chunk:
            if allow_clean_eof and not data:
                return None

            raise ConnectionError("Connection closed unexpectedly")

        data.extend(chunk)

    return bytes(data)


def receive_frame(conn):
    """
    Frame format:
    [4-byte length][message data]
    """

    # Receive 4-byte header
    header = receive_exact(conn, 4, allow_clean_eof=True)

    if header is None:
        return None

    # Convert header into message length
    message_length = struct.unpack("!I", header)[0]

    if message_length > MAX_MESSAGE_SIZE:
        raise ValueError("Message exceeds maximum allowed size")

    # Receive actual message
    message = receive_exact(conn, message_length)

    return message


def send_frame(conn, message):
    """
    Send a message using 4-byte length framing.
    """

    if len(message) > MAX_MESSAGE_SIZE:
        raise ValueError("Message is too large")

    # Create 4-byte big-endian length header
    header = struct.pack("!I", len(message))

    # Send header and message together
    conn.sendall(header + message)


def main():

    # Create TCP socket
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        # Bind server to IP address and port
        server.bind((HOST, PORT))

        # Listen for incoming client connections
        server.listen(1)

        print(f"Server listening on {HOST}:{PORT}")

        # Accept client connection
        conn, address = server.accept()

        with conn:
            print(f"Client connected: {address}")

            while True:

                # Receive framed message
                message = receive_frame(conn)

                if message is None:
                    print("Client disconnected")
                    break

                # Display received message
                decoded_message = message.decode(
                    "utf-8", errors="replace"
                )

                print(f"Received: {decoded_message}")

                # Prepare response
                response = f"OK: {len(message)} bytes".encode("utf-8")

                # Send response to client
                send_frame(conn, response)

                print(f"Response sent: {response.decode('utf-8')}")

    except (OSError, ConnectionError, ValueError) as error:
        print(f"Server error: {error}")

    finally:
        server.close()
        print("Server closed")


if __name__ == "__main__":
    main()
