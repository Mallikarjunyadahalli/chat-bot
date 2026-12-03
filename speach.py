
try:
    import pyttsx3
    engine = pyttsx3.init()

except Exception:
    engine = None
    
def speach():
    data = input("Enter your text: ")
    if engine:
        engine.say(text=data)
        engine.runAndWait()


speach()