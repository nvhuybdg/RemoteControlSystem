import socket
import struct
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import io

SERVER_IP = "127.0.0.1"   # nếu test cùng máy thì giữ nguyên
PORT = 12345


class RemoteClientGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Remote Control Client")
        self.root.geometry("1000x700")

        self.client = None
        self.photo = None

        self.build_gui()
        self.connect_to_server()

    def build_gui(self):
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10)

        tk.Button(top_frame, text="Mở Notepad", width=18, command=self.open_notepad).grid(row=0, column=0, padx=5)
        tk.Button(top_frame, text="Đóng Notepad", width=18, command=self.close_notepad).grid(row=0, column=1, padx=5)
        tk.Button(top_frame, text="Chụp màn hình", width=18, command=self.get_screenshot).grid(row=0, column=2, padx=5)
        tk.Button(top_frame, text="Thoát", width=18, command=self.exit_program).grid(row=0, column=3, padx=5)

        self.status_label = tk.Label(self.root, text="Chưa kết nối", fg="blue")
        self.status_label.pack(pady=5)

        self.log_text = tk.Text(self.root, height=8, width=110)
        self.log_text.pack(pady=10)

        self.image_label = tk.Label(self.root, text="Ảnh screenshot sẽ hiện ở đây", bd=2, relief="sunken")
        self.image_label.pack(fill="both", expand=True, padx=10, pady=10)

    def log(self, text):
        self.log_text.insert(tk.END, text + "\n")
        self.log_text.see(tk.END)

    def connect_to_server(self):
        try:
            self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client.connect((SERVER_IP, PORT))
            self.status_label.config(text=f"Đã kết nối tới {SERVER_IP}:{PORT}", fg="green")
            self.log("Đã kết nối server.")
        except Exception as e:
            self.status_label.config(text="Kết nối thất bại", fg="red")
            messagebox.showerror("Lỗi kết nối", str(e))

    def send_text(self, text):
        data = text.encode("utf-8")
        self.client.sendall(struct.pack("!I", len(data)))
        self.client.sendall(data)

    def recv_text(self):
        raw_len = self.recvall(4)
        if not raw_len:
            return None
        data_len = struct.unpack("!I", raw_len)[0]
        data = self.recvall(data_len)
        if not data:
            return None
        return data.decode("utf-8")

    def recv_bytes(self):
        raw_len = self.recvall(4)
        if not raw_len:
            return None
        data_len = struct.unpack("!I", raw_len)[0]
        return self.recvall(data_len)

    def recvall(self, n):
        data = b""
        while len(data) < n:
            packet = self.client.recv(n - len(data))
            if not packet:
                return None
            data += packet
        return data

    def send_command(self, command):
        try:
            self.send_text(command)
            response = self.recv_text()
            return response
        except Exception as e:
            messagebox.showerror("Lỗi gửi lệnh", str(e))
            return None

    def open_notepad(self):
        response = self.send_command("open_notepad")
        if response:
            self.log(response)

    def close_notepad(self):
        response = self.send_command("close_notepad")
        if response:
            self.log(response)

    def get_screenshot(self):
        try:
            self.send_text("screenshot")
            response = self.recv_text()

            if response == "IMAGE":
                image_data = self.recv_bytes()
                if image_data is None:
                    self.log("Lỗi: không nhận được ảnh.")
                    return

                image = Image.open(io.BytesIO(image_data))

                max_width = 900
                max_height = 500
                image.thumbnail((max_width, max_height))

                self.photo = ImageTk.PhotoImage(image)
                self.image_label.config(image=self.photo, text="")
                self.log("Đã nhận screenshot từ server.")
            else:
                self.log(response if response else "Không có phản hồi từ server.")
        except Exception as e:
            messagebox.showerror("Lỗi screenshot", str(e))

    def exit_program(self):
        try:
            response = self.send_command("exit")
            if response:
                self.log(response)
        except:
            pass

        try:
            if self.client:
                self.client.close()
        except:
            pass

        self.root.destroy()


def main():
    root = tk.Tk()
    app = RemoteClientGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()