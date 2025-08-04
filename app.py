import os
from flask import Flask, render_template, request, send_file, redirect, url_for, flash
import requests
from io import BytesIO

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'secret-key')

# Set your Gemini Studio AI key and endpoint here or via environment variables
# GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'your-gemini-api-key')
GEMINI_API_KEY = 'YOUR_GEMINI_API_KEY'  # Replace with your actual Gemini API key
GEMINI_API_URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent'

@app.route('/', methods=['GET', 'POST'])
def index():
    newsletter_html = None
    if request.method == 'POST':
        prompt = request.form.get('prompt')
        details = request.form.get('details')
        if not prompt or not details:
            flash('Please provide both prompt and details.', 'danger')
            return redirect(url_for('index'))
        headers = {'Content-Type': 'application/json'}
        params = {'key': GEMINI_API_KEY}
        data = {
            "contents": [
                {"parts": [
                    {"text": f"Prompt: {prompt}\nDetails: {details}\nGenerate a newsletter in HTML format."}
                ]}
            ]
        }
        try:
            response = requests.post(GEMINI_API_URL, headers=headers, params=params, json=data)
            response.raise_for_status()
            result = response.json()
            newsletter_html = result.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
            # Remove any extra explanation or markdown before <html> and after </html>
            if newsletter_html:
                lower_html = newsletter_html.lower()
                start_html = lower_html.find('<html')
                end_html = lower_html.find('</html>')
                if start_html != -1 and end_html != -1:
                    newsletter_html = newsletter_html[start_html:end_html+7]
            if not newsletter_html:
                flash('No newsletter content generated.', 'warning')
                return redirect(url_for('index'))
            from urllib.parse import quote
            return redirect(url_for('success', newsletter_html=quote(newsletter_html)))
        except Exception as e:
            flash(f'Error generating newsletter: {e}', 'danger')
            return redirect(url_for('index'))
    return render_template('index.html', newsletter_html=newsletter_html)

# Success page route
@app.route('/success')
def success():
    from urllib.parse import unquote
    newsletter_html = request.args.get('newsletter_html', '')
    newsletter_html = unquote(newsletter_html)
    return render_template('success.html', newsletter_html=newsletter_html)

@app.route('/download', methods=['POST'])
def download():
    html_content = request.form.get('newsletter_html')
    if not html_content:
        flash('No newsletter content to download.', 'danger')
        return redirect(url_for('index'))
    # If the content is quoted, unquote it
    from urllib.parse import unquote
    try:
        html_content = unquote(html_content)
    except Exception:
        pass
    buffer = BytesIO()
    buffer.write(html_content.encode('utf-8'))
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name='newsletter.html', mimetype='text/html')

# Route for example prompts page
@app.route('/examples')
def examples():
    return render_template('examples.html')

    
if __name__ == '__main__':
    app.run(debug=True)



