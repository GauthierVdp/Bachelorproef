import pyautogui
import time
import os
from pynput import keyboard

# ==========================================================
# CONFIGURATIE (Aanpassen voor jouw PC)
# ==========================================================
# Zorg dat dit pad klopt met jouw Steam installatie!
GMOD_DATA_PATH = r"C:\Program Files (x86)\Steam\steamapps\common\GarrysMod\garrysmod\data\recoil_bridge.txt"

# pixels per graad (Finetune deze waardes in-game)
SENS_X = 17.0  # Kracht voor Horizontaal (Yaw)
SENS_Y = 17.0  # Kracht voor Verticaal (Pitch)
# ==========================================================

class AntiRecoilBridge:
    def __init__(self):
        self.enabled = False
        self.last_timestamp = ""
        
        print("--- Bachelorproef: Random Recoil Compensator ---")
        print(f"Monitorpad: {GMOD_DATA_PATH}")
        print("Druk op F6 om de compensatie te starten/stoppen.")
        
        # Start Keyboard Listener
        self.listener = keyboard.Listener(on_press=self.on_press)
        self.listener.start()
        
        self.run_engine()

    def on_press(self, key):
        if key == keyboard.Key.f6:
            self.enabled = not self.enabled
            status = "GEACTIVEERD" if self.enabled else "GEDEACTIVEERD"
            print(f"[*] Status: {status}")

    def run_engine(self):
        while True:
            if self.enabled and os.path.exists(GMOD_DATA_PATH):
                try:
                    # Lees de data uit de bridge
                    with open(GMOD_DATA_PATH, "r") as f:
                        data = f.read().split("|")
                    
                    if len(data) == 3:
                        pitch_val = float(data[0]) # Omhoog/Omlaag
                        yaw_val   = float(data[1]) # Links/Rechts
                        timestamp = data[2]

                        # Alleen reageren als het een nieuwe kogel is
                        if timestamp != self.last_timestamp:
                            self.last_timestamp = timestamp
                            
                            # BEREKENING:
                            # We vermenigvuldigen de GMod graden met onze pixel-multiplier.
                            # We gebruiken een MIN-teken om de beweging te inverteren.
                            move_x = -(yaw_val * SENS_X)
                            move_y = -(pitch_val * SENS_Y)
                            
                            # Voer de compensatie uit
                            # Geen duration voor maximale reactiesnelheid
                            pyautogui.moveRel(move_x, move_y)
                            
                except Exception as e:
                    # Soms is het bestand bezet door GMod, we negeren die fout kortstondig
                    pass
            
            # Ultra-snelle check (1000 keer per seconde)
            time.sleep(0.001)

if __name__ == "__main__":
    # FAILSAFE: Muis naar de uiterste hoek van je scherm trekken stopt het script
    pyautogui.FAILSAFE = True
    try:
        AntiRecoilBridge()
    except KeyboardInterrupt:
        print("\nScript afgesloten.")