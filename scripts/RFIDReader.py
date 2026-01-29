# Imports
from pirc522 import RFID
from fonctions_texte import alert


# Definition de la classe RFIDReader
class RFIDReader:
    def __init__(self, pin_irq=None):
        self.rdr = RFID(pin_irq=pin_irq)

    def detect_badge(self):
        try:
            error, tag_type = self.rdr.request()
            if not error:
                error, uid = self.rdr.anticoll()
                if not error:
                    uid_str = ''.join(f'{byte:02X}' for byte in uid)
                    return uid_str
        except Exception as e:
            alert(f"Erreur lors de la détection du badge : {e}")
        return None

    def cleanup(self):
        try:
            self.rdr.cleanup()
        except Exception as e:
            alert(f"Erreur lors du nettoyage du lecteur RFID : {e}")

