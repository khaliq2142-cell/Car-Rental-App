import pywhatkit
import auth
import database
from PyQt5.QtCore import QThread, pyqtSignal
import time

def format_pak_number(number: str) -> str:
    """Convert local 03xx-xxxxxxx or 03xxxxxxxxx to +923xxxxxxxxx."""
    # Remove dashes and spaces
    clean = "".join(filter(str.isdigit, number))
    
    if clean.startswith("0"):
        return "+92" + clean[1:]
    elif clean.startswith("92"):
        return "+" + clean
    elif not clean.startswith("+") and len(clean) == 10:
        return "+92" + clean
    return number # Return as is if already formatted or unknown

class WhatsappThread(QThread):
    finished = pyqtSignal(bool, str)

    def __init__(self, phone, message):
        super().__init__()
        self.phone = phone
        self.message = message

    def run(self):
        try:
            # sendwhatmsg_instantly(phone, message, wait_time=15, tab_close=True, close_time=3)
            # wait_time is how long it waits for browser to load before typing
            pywhatkit.sendwhatmsg_instantly(
                phone_no=self.phone,
                message=self.message,
                wait_time=15,
                tab_close=False # Keeping open to ensure it sends, or True if stable
            )
            auth.log_activity(f"WhatsApp message sent to {self.phone}")
            self.finished.emit(True, "Message sent trigger successful.")
        except Exception as e:
            auth.log_activity(f"WhatsApp failed for {self.phone}: {e}")
            self.finished.emit(False, str(e))

def get_rental_template(rental_data: dict) -> str:
    """
    Template Format:
    Al Abbas Rent A Car
    
    Dear Customer,
    Your car booking is confirmed.
    
    Car: {Car Name}
    Days: {Total Days}
    Amount: {Total Amount}
    
    Thank you!
    """
    return (
        "Al Abbas Rent A Car\n\n"
        "Dear Customer,\n"
        "Your car booking is confirmed.\n\n"
        f"Car: {rental_data['car_name']}\n"
        f"Days: {rental_data['total_days']}\n"
        f"Amount: Rs. {rental_data['total_rent']:,.0f}\n\n"
        "Thank you!"
    )
