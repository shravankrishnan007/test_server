# udp_server.py
import socket
import threading

# --- Configuration ---
SERVER_IP = ''  # Bind to all interfaces
SERVER_PORT = 12345
BUFFER_SIZE = 1024

# --- Global State ---
clients = []  # Stores tuples: (address, username)
lock = threading.Lock()

def handle_client_message(data, addr, server_socket):
    """
    Handles messages from clients.
    For registration, store client and send peer info if available.
    For chat, forward messages to peer.
    """
    global clients

    msg = data.decode('utf-8')

    with lock:
        if msg.startswith("register"):
            # Extract username
            parts = msg.split(":", 1)
            username = parts[1] if len(parts) > 1 else f"Guest{len(clients)+1}"
            clients.append((addr, username))
            print(f"[{username}] registered from {addr}")

            # If at least 2 clients, send each other's info
            if len(clients) >= 2:
                c1_addr, c1_name = clients[0]
                c2_addr, c2_name = clients[1]

                # Send peer info as "IP:PORT"
                server_socket.sendto(f"{c2_addr[0]}:{c2_addr[1]}".encode(), c1_addr)
                server_socket.sendto(f"{c1_addr[0]}:{c1_addr[1]}".encode(), c2_addr)

        else:
            # Forward any other message to all peers except sender
            for c_addr, _ in clients:
                if c_addr != addr:
                    server_socket.sendto(data, c_addr)

def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    server_socket.bind((SERVER_IP, SERVER_PORT))

    print(f"UDP Rendezvous Server listening on {SERVER_IP}:{SERVER_PORT}")

    try:
        while True:
            data, addr = server_socket.recvfrom(BUFFER_SIZE)
            threading.Thread(target=handle_client_message, args=(data, addr, server_socket)).start()
    except KeyboardInterrupt:
        print("Server shutting down.")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        server_socket.close()

if __name__ == "__main__":
    main()
