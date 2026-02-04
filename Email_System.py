import tkinter as tk
from tkinter import messagebox
import pyttsx3
import speech_recognition as sr
import smtplib
import imaplib
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import decode_header
import time


class AccessibleEmailSystem:

    def __init__(self, root):
        self.root = root
        self.root.title("Accessible Email System - Voice Controlled")
        self.root.geometry("1000x700")

        self.recognizer = sr.Recognizer()

        self.email_address = ""
        self.email_password = ""
        self.smtp_server = ""
        self.imap_server = ""

        self.emails = []
        self.current_index = 0

        self.setup_ui()
        self.speak("Welcome to Voice Controlled Email System for Visually Impaired Users.")
        self.root.after(3000, self.start_voice_setup)

    def speak(self, text):
        print(f"Speaking: {text}")
        try:
            engine = pyttsx3.init()
            engine.setProperty('rate', 150)
            engine.setProperty('volume', 1.0)
            engine.say(text)
            engine.runAndWait()
            engine.stop()
            del engine
            time.sleep(0.2)
        except Exception as e:
            print(f"Speech error: {e}")

    def listen(self):
        try:
            with sr.Microphone() as source:
                print("Adjusting for ambient noise... Please wait.")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening now... SPEAK NOW!")
                self.speak("Listening...")
                audio = self.recognizer.listen(source, timeout=20, phrase_time_limit=20)
                print("Processing speech...")
                text = self.recognizer.recognize_google(audio)
                print(f"Recognized: {text}")
                return text
        except sr.WaitTimeoutError:
            print("Listening timeout - no speech detected")
            self.speak("I didn't hear anything. Please speak louder.")
            return ""
        except sr.UnknownValueError:
            print("Could not understand audio")
            self.speak("Sorry, I couldn't understand that. Please speak more clearly.")
            return ""
        except sr.RequestError as e:
            print(f"Speech recognition service error: {e}")
            self.speak("Speech recognition service unavailable. Check your internet connection.")
            return ""
        except Exception as e:
            print(f"Error during listening: {e}")
            return ""

    def setup_ui(self):
        bg = "#000000"
        fg = "#FFFF00"

        self.root.configure(bg=bg)

        title = tk.Label(self.root, text="Voice Controlled Email System",
                         font=("Arial", 28, "bold"), bg=bg, fg=fg)
        title.pack(pady=30)

        self.status_label = tk.Label(self.root, text="Status: Starting...",
                                     font=("Arial", 18), bg=bg, fg=fg)
        self.status_label.pack(pady=20)

        self.email_display = tk.Text(self.root, font=("Arial", 14),
                                     bg=bg, fg=fg, height=20, width=90,
                                     wrap=tk.WORD)
        self.email_display.pack(pady=30, padx=30, fill=tk.BOTH, expand=True)

    def start_voice_setup(self):
        try:
            self.update_status("Voice Setup Starting")
            time.sleep(1)
            self.speak("Let's set up your email account using voice commands.")
            time.sleep(1)
            self.root.after(1000, self.ask_for_email)

        except Exception as e:
            print(f"Exception in start_voice_setup: {e}")
            self.speak(f"Error during setup.")
            self.update_status(f"Error: {str(e)}")
            self.speak("Please check your microphone and try again.")
            time.sleep(3)

    def ask_for_email(self):
        self.speak("Let me help you enter your email address step by step.")
        time.sleep(1)

        # Get username part
        self.speak("First, say your email username. Just the part before the at symbol.")
        time.sleep(0.5)
        self.speak("For example, if your email is john smith at gmail dot com, just say: john smith")
        time.sleep(1)
        self.speak("Start speaking now!")

        username = self.listen()
        if not username:
            self.speak("Let's try again.")
            time.sleep(1)
            self.root.after(1000, self.ask_for_email)
            return

        username = username.lower().replace(" ", "")
        self.speak(f"I heard: {username}.")
        time.sleep(1)
        self.speak("Say YES to confirm, or say NO to try again.")
        time.sleep(0.5)

        confirmation = self.listen()
        if not confirmation:
            self.speak("I didn't hear you. Let's start over.")
            self.root.after(1000, self.ask_for_email)
            return

        print(f"Confirmation response: {confirmation.lower()}")

        if "yes" in confirmation.lower() or "yeah" in confirmation.lower() or "yep" in confirmation.lower():
            self.speak("Great!")
        else:
            self.speak("Let's try again.")
            self.root.after(1000, self.ask_for_email)
            return

        # Get domain
        time.sleep(1)
        self.speak("Now say your email provider.")
        time.sleep(0.5)
        self.speak("Say gmail, or outlook, or yahoo.")
        time.sleep(1)
        self.speak("Start speaking now!")

        domain = self.listen()
        if not domain:
            self.speak("I didn't hear anything. Let's try again from username.")
            time.sleep(1)
            self.root.after(1000, self.ask_for_email)
            return

        domain = domain.lower().strip()

        # Build email based on provider
        if "gmail" in domain:
            email_addr = f"{username}@gmail.com"
            self.smtp_server = "smtp.gmail.com"
            self.imap_server = "imap.gmail.com"
            self.speak(f"Your email is: {username} at gmail dot com.")
        elif "outlook" in domain or "hotmail" in domain:
            email_addr = f"{username}@outlook.com"
            self.smtp_server = "smtp-mail.outlook.com"
            self.imap_server = "outlook.office365.com"
            self.speak(f"Your email is: {username} at outlook dot com.")
        elif "yahoo" in domain:
            email_addr = f"{username}@yahoo.com"
            self.smtp_server = "smtp.mail.yahoo.com"
            self.imap_server = "imap.mail.yahoo.com"
            self.speak(f"Your email is: {username} at yahoo dot com.")
        else:
            self.speak("I didn't recognize that provider. Please say gmail, outlook, or yahoo.")
            self.root.after(1000, self.ask_for_email)
            return

        time.sleep(1)
        self.speak("Say YES to confirm, or NO to start over.")
        time.sleep(0.5)

        confirmation = self.listen()
        if not confirmation:
            self.speak("I didn't hear you. Let's start over.")
            self.root.after(1000, self.ask_for_email)
            return

        if "yes" in confirmation.lower() or "yeah" in confirmation.lower() or "yep" in confirmation.lower():
            self.speak("Perfect!")
        else:
            self.speak("Let's start over.")
            self.root.after(1000, self.ask_for_email)
            return

        self.email_address = email_addr
        time.sleep(1)
        self.root.after(1000, self.ask_for_password)

    def ask_for_password(self):
        self.speak("Great! Now please say your app password.")
        time.sleep(0.5)
        self.speak("Say each character one by one.")
        time.sleep(0.5)
        self.speak("For example: a b c d one two three four")
        time.sleep(1)

        password = self.listen_for_password()
        if not password or len(password) < 8:
            self.speak("Password too short. Let's try again.")
            time.sleep(1)
            self.root.after(1000, self.ask_for_password)
            return

        self.email_password = password

        self.speak("Email configured successfully!")
        self.update_status("Email Configured")
        time.sleep(1)
        self.root.after(2000, self.main_menu)

    def listen_for_email(self):
        email_text = self.listen()
        if not email_text:
            return ""

        email_text = email_text.lower()

        # Replace common speech patterns for email
        email_text = email_text.replace(" at ", "@")
        email_text = email_text.replace(" @ ", "@")
        email_text = email_text.replace("@", "@")

        # Replace dots
        email_text = email_text.replace(" dot ", ".")
        email_text = email_text.replace(" period ", ".")
        email_text = email_text.replace(" point ", ".")

        # Remove all remaining spaces
        email_text = email_text.replace(" ", "")

        print(f"Processed email: {email_text}")
        return email_text

    def listen_for_password(self):
        password_text = self.listen()
        if not password_text:
            return ""

        password_text = password_text.replace(" ", "")
        return password_text

    def main_menu(self):
        self.update_status("Main Menu")
        self.speak("Main menu. What would you like to do today?")
        self.speak("You can say: compose email, check emails, read emails, or exit")

        command = self.listen()
        if not command:
            self.root.after(1000, self.main_menu)
            return

        command = command.lower()

        if "compose" in command or "send" in command or "write" in command:
            self.compose_email_voice()
        elif "check" in command or "fetch" in command or "get" in command:
            self.check_emails_voice()
        elif "read" in command:
            self.read_emails_voice()
        elif "exit" in command or "quit" in command or "close" in command:
            self.speak("Goodbye!")
            self.root.quit()
        else:
            self.speak("I didn't understand that. Please try again.")
            self.root.after(1000, self.main_menu)

    def compose_email_voice(self):
        self.update_status("Composing Email")
        self.speak("Composing a new email.")

        self.speak("Please say the recipient's email address.")
        to_addr = self.listen_for_email()
        if not to_addr:
            self.speak("Cancelled. Returning to main menu.")
            self.root.after(1000, self.main_menu)
            return

        self.speak(f"Sending to {to_addr}. Is this correct? Say yes or no.")
        confirmation = self.listen()
        if "yes" not in confirmation.lower():
            self.speak("Let's try again.")
            self.root.after(1000, self.compose_email_voice)
            return

        self.speak("What is the subject of your email?")
        subject = self.listen()
        if not subject:
            self.speak("Cancelled. Returning to main menu.")
            self.root.after(1000, self.main_menu)
            return

        self.speak(f"Subject is: {subject}")

        self.speak("Now, please speak your message. When you finish, stay silent for 3 seconds, then say: send")
        self.speak("Start speaking your message now.")

        body = self.listen_long_message()
        if not body:
            self.speak("Cancelled. Returning to main menu.")
            self.root.after(1000, self.main_menu)
            return

        self.speak("I heard your message. Let me read it back to you.")
        self.speak(body)

        self.speak("To send this email, say send. To cancel, say cancel.")
        confirm = self.listen()

        if "send" in confirm.lower():
            self.send_email_now(to_addr, subject, body)
        else:
            self.speak("Email cancelled. Returning to main menu.")
            self.root.after(1000, self.main_menu)

    def listen_long_message(self):
        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                self.speak("Listening for your message...")
                audio = self.recognizer.listen(source, timeout=10, phrase_time_limit=30)
                text = self.recognizer.recognize_google(audio)
                return text
        except sr.UnknownValueError:
            self.speak("Sorry, I couldn't understand that.")
            return ""
        except sr.RequestError:
            self.speak("Speech recognition service unavailable.")
            return ""
        except Exception as e:
            self.speak("An error occurred while listening.")
            return ""

    def send_email_now(self, to_addr, subject, body):
        self.update_status("Sending Email")
        self.speak("Sending email now...")

        try:
            msg = MIMEMultipart()
            msg['From'] = self.email_address
            msg['To'] = to_addr
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))

            server = smtplib.SMTP(self.smtp_server, 587)
            server.starttls()
            server.login(self.email_address, self.email_password)
            server.send_message(msg)
            server.quit()

            self.speak("Email sent successfully!")
            self.update_status("Email Sent")
            self.root.after(2000, self.main_menu)
        except Exception as e:
            print(f"Error sending email: {e}")
            self.speak("Error sending email. Please check your credentials.")
            self.update_status("Error Sending Email")
            self.root.after(2000, self.main_menu)

    def check_emails_voice(self):
        self.update_status("Checking Emails")
        self.speak("Checking your emails now. Please wait.")

        try:
            mail = imaplib.IMAP4_SSL(self.imap_server)
            mail.login(self.email_address, self.email_password)
            mail.select('inbox')

            _, messages = mail.search(None, 'ALL')
            email_ids = messages[0].split()

            self.emails = []

            recent_count = min(10, len(email_ids))
            for email_id in email_ids[-recent_count:]:
                _, msg_data = mail.fetch(email_id, '(RFC822)')
                msg = email.message_from_bytes(msg_data[0][1])

                subject = self.decode_header_value(msg['subject'])
                from_addr = self.decode_header_value(msg['from'])

                body = ""
                if msg.is_multipart():
                    for part in msg.walk():
                        if part.get_content_type() == "text/plain":
                            body = part.get_payload(decode=True).decode()
                            break
                else:
                    body = msg.get_payload(decode=True).decode()

                self.emails.append({
                    'from': from_addr,
                    'subject': subject,
                    'body': body[:1000]
                })

            mail.close()
            mail.logout()

            self.current_index = 0
            count = len(self.emails)
            self.speak(f"You have {count} recent emails.")
            self.update_status(f"Found {count} Emails")

            self.speak("Would you like me to read them? Say yes or no.")
            response = self.listen()

            if "yes" in response.lower():
                self.read_emails_voice()
            else:
                self.root.after(1000, self.main_menu)

        except Exception as e:
            print(f"Error checking emails: {e}")
            self.speak("Error checking emails. Please verify your credentials.")
            self.update_status("Error Checking Emails")
            self.root.after(2000, self.main_menu)

    def read_emails_voice(self):
        if not self.emails:
            self.speak("No emails to read. Would you like to check for new emails?")
            response = self.listen()
            if "yes" in response.lower():
                self.check_emails_voice()
            else:
                self.root.after(1000, self.main_menu)
            return

        self.read_current_email_voice()

    def read_current_email_voice(self):
        if not self.emails:
            self.speak("No emails available.")
            self.root.after(1000, self.main_menu)
            return

        email_data = self.emails[self.current_index]
        self.display_current_email()

        self.speak(f"Email {self.current_index + 1} of {len(self.emails)}")
        self.speak(f"From: {email_data['from']}")
        self.speak(f"Subject: {email_data['subject']}")
        self.speak(f"Message: {email_data['body']}")

        self.speak("Say next for next email, previous for previous email, or menu to return to main menu.")
        command = self.listen()

        if not command:
            self.root.after(1000, self.main_menu)
            return

        command = command.lower()

        if "next" in command:
            if self.current_index < len(self.emails) - 1:
                self.current_index += 1
                self.root.after(500, self.read_current_email_voice)
            else:
                self.speak("This is the last email.")
                self.root.after(1000, self.main_menu)
        elif "previous" in command or "back" in command:
            if self.current_index > 0:
                self.current_index -= 1
                self.root.after(500, self.read_current_email_voice)
            else:
                self.speak("This is the first email.")
                self.root.after(1000, self.main_menu)
        elif "menu" in command or "main" in command:
            self.root.after(1000, self.main_menu)
        else:
            self.speak("I didn't understand. Returning to main menu.")
            self.root.after(1000, self.main_menu)

    def display_current_email(self):
        if not self.emails:
            return

        email_data = self.emails[self.current_index]
        self.email_display.delete(1.0, tk.END)
        content = f"Email {self.current_index + 1}/{len(self.emails)}\n\n"
        content += f"From: {email_data['from']}\n\n"
        content += f"Subject: {email_data['subject']}\n\n"
        content += f"Body:\n{email_data['body']}"
        self.email_display.insert(1.0, content)

    def decode_header_value(self, value):
        if value is None:
            return ""
        decoded = decode_header(value)
        return ' '.join([str(t[0], t[1] or 'utf-8') if isinstance(t[0], bytes) else t[0] for t in decoded])

    def update_status(self, text):
        self.status_label.config(text=f"Status: {text}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AccessibleEmailSystem(root)
    root.mainloop()