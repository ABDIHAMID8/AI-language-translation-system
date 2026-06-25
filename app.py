from flask import Flask,redirect,render_template, request

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def home():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    # This reads the data typed into your login form fields
    identity = request.form.get('username')
    password = request.form.get('password')
    
    if identity == "hamkidy" and password == "12345":
        return redirect("/translator")
    else:
        return "<h2>Invalid credentials</h2>", 401
@app.route("/translator", methods=["GET"])
def translator_home():
    try:
        return render_template("translator.html")
    except Exception as e:
        return f"<h1>Error loading template: {e}</h1><p>Make sure translator.html is inside your templates folder!</p>"


@app.route("/translate", methods=["POST"])
def handle_translation():
    import docx
    from deep_translator import GoogleTranslator
    from gtts import gTTS

    target_lang = request.form.get("target_lang", "es")
    translated_text = ""

    # 1. Handle Document Upload Translation
    if "document" in request.files and request.files["document"].filename != "":
        file = request.files["document"]
        if file.filename.endswith(".txt"):
            text_content = file.read().decode("utf-8")
        elif file.filename.endswith(".docx"):
            doc = docx.Document(file)
            text_content = "\n".join([p.text for p in doc.paragraphs])
        else:
            return "Unsupported file format. Please upload .txt or .docx"

        translated_text = GoogleTranslator(
            source="auto", target=target_lang
        ).translate(text_content)

    # 2. Handle Text / Voice Typing Translation
    else:
        text_to_translate = request.form.get("text", "")
        if text_to_translate:
            translated_text = GoogleTranslator(
                source="auto", target=target_lang
            ).translate(text_to_translate)

    # 3. Generate Audio Voice Output if requested
    voice_url = None
    if translated_text and request.form.get("generate_voice") == "true":
        import os

        tts = gTTS(text=translated_text, lang=target_lang)
        static_dir = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "static"
        )
        if not os.path.exists(static_dir):
            os.makedirs(static_dir)

        audio_path = os.path.join(static_dir, "output.mp3")
        tts.save(audio_path)
        voice_url = "/static/output.mp3"

    return render_template(
        "translator.html",
        original_text=request.form.get("text", ""),
        translated_text=translated_text,
        voice_url=voice_url,
        target_lang=target_lang,
    )
if __name__ == '__main__':
    app.run(debug=True)