import os
import re
import json
import subprocess
from datetime import datetime

class RV2_Brain:
    def __init__(self, memory_file="rv2_memory.json"):
        self.name = "R V2.0"
        self.memory_file = memory_file
        self.memory = self.load_memory()
        self.intents = {
            r"\b(halo|hai|hey)\b": self.greet,
            r"\b(jam berapa|waktu)\b": self.get_time,
            r"\b(sistem|status hp)\b": self.system_status,
            r"\b(ingat|ingatlah) (.*)\b": self.memorize,
            r"\b(apa yang kamu ingat|memori)\b": self.recall_memory,
            r"\b(kamera|foto)\b": self.take_photo,
            r"\b(baterai|battery)\b": self.check_battery
        }

    def load_memory(self):
        if os.path.exists(self.memory_file):
            with open(self.memory_file, 'r') as f:
                return json.load(f)
        return {"user_data": [], "learned_facts": []}

    def save_memory(self):
        with open(self.memory_file, 'w') as f:
            json.dump(self.memory, f, indent=4)

    def greet(self, match):
        return f"Halo bro! {self.name} siap menerima perintah."

    def get_time(self, match):
        now = datetime.now().strftime("%H:%M:%S - %d %b %Y")
        return f"Sekarang jam {now}."

    def memorize(self, match):
        fact = match.group(2)
        self.memory["learned_facts"].append(fact)
        self.save_memory()
        return f"Sip, data '{fact}' udah masuk ke database gw."

    def recall_memory(self, match):
        facts = self.memory.get("learned_facts", [])
        if not facts:
            return "Database gw masih kosong nih."
        return "Ini yang gw ingat:\n- " + "\n- ".join(facts)

    # --- Integrasi Hardware HP (via Termux API) ---
    
    def check_battery(self, match):
        try:
            result = subprocess.run(['termux-battery-status'], capture_output=True, text=True)
            data = json.loads(result.stdout)
            return f"Baterai lu sekarang {data['percentage']}%. Status: {data['status']}."
        except Exception:
            return "Gagal akses baterai. Pastiin lu udah install Termux-API (pkg install termux-api)."

    def take_photo(self, match):
        try:
            filename = f"RV2_capture_{datetime.now().strftime('%Y%m%d%H%M%S')}.jpg"
            subprocess.run(['termux-camera-photo', '-c', '0', filename])
            return f"Cekrek! Foto berhasil disimpan sebagai {filename}."
        except Exception:
            return "Gagal akses kamera. Cek permission Termux lu."

    def system_status(self, match):
        try:
            ram = subprocess.run(['free', '-m'], capture_output=True, text=True).stdout
            return f"Status Sistem:\n{ram}"
        except Exception:
            return "Gagal mengambil data sistem."

    def process_input(self, user_input):
        user_input = user_input.lower()
        for pattern, action in self.intents.items():
            match = re.search(pattern, user_input)
            if match:
                return action(match)
        return "Perintah belum ada di database gw. Lu bisa tambahin fungsinya di module gw."

def run_rv2():
    os.system('clear')
    print("="*40)
    print("      [ R V2.0 - INITIALIZED ]      ")
    print("="*40)
    ai = RV2_Brain()
    
    while True:
        try:
            cmd = input("\n[Lu]: ")
            if cmd.lower() in ['exit', 'keluar', 'quit']:
                print(f"[{ai.name}]: Shutting down... See ya!")
                break
            
            response = ai.process_input(cmd)
            print(f"[{ai.name}]: {response}")
            
        except KeyboardInterrupt:
            print(f"\n[{ai.name}]: Force exit detected. Bye!")
            break

if __name__ == "__main__":
    run_rv2()
  
