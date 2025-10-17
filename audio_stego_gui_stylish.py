import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import os
from encoder import embed_payload, estimate_capacity
from decoder import decode

# -------------------- Main GUI --------------------
class AudioStegoGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🎵 Audio Steganography Tool")
        self.geometry("750x550")
        self.resizable(False, False)
        self.configure(bg="#2c3e50")  # Dark background

        style = ttk.Style(self)
        style.theme_use('clam')
        style.configure('TLabel', background="#2c3e50", foreground="#ecf0f1", font=('Arial', 11))
        style.configure('TButton', font=('Arial', 10, 'bold'), foreground="#2c3e50")
        style.configure('TNotebook', background="#34495e")
        style.configure('TNotebook.Tab', background="#34495e", foreground="#ecf0f1", font=('Arial', 11, 'bold'))
        style.map('TButton', background=[('active','#1abc9c')])

        self.tab_control = ttk.Notebook(self)
        self.encode_tab = ttk.Frame(self.tab_control)
        self.decode_tab = ttk.Frame(self.tab_control)
        self.tab_control.add(self.encode_tab, text='Encode')
        self.tab_control.add(self.decode_tab, text='Decode')
        self.tab_control.pack(expand=1, fill='both', padx=10, pady=10)

        self.create_encode_tab()
        self.create_decode_tab()

    # ---------------- Encode Tab ----------------
    def create_encode_tab(self):
        tab = self.encode_tab

        frame_input = ttk.LabelFrame(tab, text="Input Settings", padding=10)
        frame_input.pack(fill='x', padx=10, pady=5)

        ttk.Label(frame_input, text="Select WAV:").grid(row=0, column=0, sticky='w')
        self.enc_wav_entry = ttk.Entry(frame_input, width=50)
        self.enc_wav_entry.grid(row=0, column=1, padx=5)
        ttk.Button(frame_input, text="Browse", command=lambda: self.select_file(self.enc_wav_entry, [('WAV Files','*.wav')])).grid(row=0, column=2, padx=5)

        ttk.Label(frame_input, text="Message:").grid(row=1, column=0, sticky='nw', pady=(5,0))
        self.enc_msg_text = tk.Text(frame_input, height=5, width=50)
        self.enc_msg_text.grid(row=1, column=1, columnspan=2, pady=5)

        ttk.Label(frame_input, text="Or select file:").grid(row=2, column=0, sticky='w')
        self.enc_file_entry = ttk.Entry(frame_input, width=50)
        self.enc_file_entry.grid(row=2, column=1, pady=5)
        ttk.Button(frame_input, text="Browse", command=lambda: self.select_file(self.enc_file_entry)).grid(row=2, column=2, padx=5)

        frame_options = ttk.LabelFrame(tab, text="Options", padding=10)
        frame_options.pack(fill='x', padx=10, pady=5)

        ttk.Label(frame_options, text="Bits per sample:").grid(row=0, column=0, sticky='w')
        self.enc_bits = ttk.Combobox(frame_options, values=[1,2], width=5)
        self.enc_bits.current(0)
        self.enc_bits.grid(row=0, column=1, sticky='w', padx=5)

        ttk.Label(frame_options, text="Password (optional):").grid(row=1, column=0, sticky='w', pady=5)
        self.enc_pass_entry = ttk.Entry(frame_options, show='*', width=20)
        self.enc_pass_entry.grid(row=1, column=1, sticky='w', padx=5)

        self.enc_progress = ttk.Progressbar(tab, orient='horizontal', length=600, mode='determinate')
        self.enc_progress.pack(pady=10)

        ttk.Button(tab, text="Encode", command=self.start_encode_thread).pack(pady=5)

        self.enc_output = tk.Text(tab, height=8, width=90, bg="#ecf0f1")
        self.enc_output.pack(padx=10, pady=5)

    # ---------------- Decode Tab ----------------
    def create_decode_tab(self):
        tab = self.decode_tab

        frame_input = ttk.LabelFrame(tab, text="Input Settings", padding=10)
        frame_input.pack(fill='x', padx=10, pady=5)

        ttk.Label(frame_input, text="Select Encoded WAV:").grid(row=0, column=0, sticky='w')
        self.dec_wav_entry = ttk.Entry(frame_input, width=50)
        self.dec_wav_entry.grid(row=0, column=1, padx=5)
        ttk.Button(frame_input, text="Browse", command=lambda: self.select_file(self.dec_wav_entry, [('WAV Files','*.wav')])).grid(row=0, column=2, padx=5)

        ttk.Label(frame_input, text="Bits per sample:").grid(row=1, column=0, sticky='w', pady=5)
        self.dec_bits = ttk.Combobox(frame_input, values=[1,2], width=5)
        self.dec_bits.current(0)
        self.dec_bits.grid(row=1, column=1, sticky='w', padx=5)

        ttk.Label(frame_input, text="Password (if any):").grid(row=2, column=0, sticky='w', pady=5)
        self.dec_pass_entry = ttk.Entry(frame_input, show='*', width=20)
        self.dec_pass_entry.grid(row=2, column=1, sticky='w', padx=5)

        self.dec_progress = ttk.Progressbar(tab, orient='horizontal', length=600, mode='determinate')
        self.dec_progress.pack(pady=10)

        ttk.Button(tab, text="Decode", command=self.start_decode_thread).pack(pady=5)

        self.dec_output = tk.Text(tab, height=8, width=90, bg="#ecf0f1")
        self.dec_output.pack(padx=10, pady=5)

    # ---------------- File selection ----------------
    
    def select_file(self, entry_widget, filetypes=None):
        if filetypes is None:  
        # Default filetypes to prevent crash
         filetypes = [("All files", "*.*")]
        file_path = filedialog.askopenfilename(filetypes=filetypes)
        if file_path:
         entry_widget.delete(0, tk.END)
         entry_widget.insert(0, file_path)


    # ---------------- Encode ----------------
    def start_encode_thread(self):
        threading.Thread(target=self.encode_audio, daemon=True).start()

    def encode_audio(self):
        input_wav = self.enc_wav_entry.get()
        bits = int(self.enc_bits.get())
        password = self.enc_pass_entry.get() or None
        msg = self.enc_msg_text.get("1.0",'end-1c').strip()
        payload_file = self.enc_file_entry.get() or None

        self.enc_output.delete('1.0', tk.END)
        if not input_wav:
            self.enc_output.insert(tk.END, "Select input WAV.\n")
            return
        if not msg and not payload_file:
            self.enc_output.insert(tk.END, "Enter message or select file.\n")
            return

        try:
            capacity_bits = estimate_capacity(input_wav, bits_per_sample=bits)
            payload = msg.encode('utf-8') if msg else open(payload_file,'rb').read()
            if len(payload)*8 > capacity_bits:
                self.enc_output.insert(tk.END, f"Payload too large! Max {capacity_bits//8} bytes.\n")
                return

            output_wav = filedialog.asksaveasfilename(defaultextension=".wav", filetypes=[("WAV Files","*.wav")])
            if not output_wav:
                return

            def progress_callback(percent):
                self.enc_progress['value'] = percent
                self.update_idletasks()

            embed_payload(input_wav, output_wav, payload, bits_per_sample=bits, encrypt_password=password, progress_callback=progress_callback)
            self.enc_progress['value'] = 100
            self.enc_output.insert(tk.END, f"Encoding complete! Saved: {output_wav}\n")

        except Exception as e:
            self.enc_output.insert(tk.END, f"Error: {e}\n")

    # ---------------- Decode ----------------
    def start_decode_thread(self):
        threading.Thread(target=self.decode_audio, daemon=True).start()

    def decode_audio(self):
        input_wav = self.dec_wav_entry.get()
        bits = int(self.dec_bits.get())
        password = self.dec_pass_entry.get() or None

        self.dec_output.delete('1.0', tk.END)
        if not input_wav:
            self.dec_output.insert(tk.END, "Select encoded WAV.\n")
            return

        try:
            output_file = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files","*.txt"), ("All files","*.*")])
            def progress_callback(percent):
                self.dec_progress['value'] = percent
                self.update_idletasks()

            decode(input_wav, bits_per_sample=bits, password=password, out_file=output_file if output_file else None, progress_callback=progress_callback)
            self.dec_progress['value'] = 100
            self.dec_output.insert(tk.END, "Decoding complete!\n")
        except Exception as e:
            self.dec_output.insert(tk.END, f"Error: {e}\n")

if __name__ == "__main__":
    app = AudioStegoGUI()
    app.mainloop()
