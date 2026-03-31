import socket
import os
import io
import struct
import pyautogui

HOST = "0.0.0.0"
PORT = 12345


def send_text(conn, text):
    data = text.encode("utf-8")
    conn.sendall(struct.pack("!I", len(data)))
    conn.sendall(data)


def recv_text(conn):
    raw_len = recvall(conn, 4)
    if not raw_len:
        return None
    data_len = struct.unpack("!I", raw_len)[0]
    data = recvall(conn, data_len)
    if not data:
        return None
    return data.decode("utf-8")


def send_bytes(conn, data):
    conn.sendall(struct.pack("!I", len(data)))
    conn.sendall(data)


def recvall(conn, n):
    data = b""
    while len(data) < n:
        packet = conn.recv(n - len(data))
        if not packet:
            return None
        data += packet
    return data


def take_screenshot_bytes():
    image = pyautogui.screenshot()
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def handle_command(conn, command):
    if command == "open_notepad":
        os.system("notepad")
        send_text(conn, "OK: Đã mở Notepad")

    elif command == "close_notepad":
        os.system("taskkill /IM notepad.exe /F")
        send_text(conn, "OK: Đã đóng Notepad")

    elif command == "screenshot":
        send_text(conn, "IMAGE")
        image_data = take_screenshot_bytes()
        send_bytes(conn, image_data)

    elif command == "exit":
        send_text(conn, "OK: Đã thoát kết nối")
        return False

    else:
        send_text(conn, "ERROR: Lệnh không hợp lệ")

    return True


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(1)

    print(f"Server đang chờ tại {HOST}:{PORT} ...")

    conn, addr = server.accept()
    print("Đã kết nối với:", addr)

    running = True
    while running:
        command = recv_text(conn)
        if command is None:
            break

        print("Nhận lệnh:", command)
        running = handle_command(conn, command)

    conn.close()
    server.close()
    print("Server đã đóng.")


if __name__ == "__main__":
    main()