import os
from flask import Flask, render_template, request, redirect
import yt_dlp

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/get_link', methods=['POST'])
def get_link():
    url = request.form.get('video_url')
    if not url:
        return redirect('/')

    try:
        # إعدادات قوية لجلب كل المنصات
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'format': 'best',
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            formats = info.get('formats', [])
            
            # تجميع الجودات المتاحة (فيديو + صوت) لضمان سهولة التحميل
            available_qualities = []
            seen_res = set() # لمنع تكرار نفس الجودة
            
            # نمر على الصيغ من الأفضل للأقل
            for f in reversed(formats):
                res = f.get('format_note') or f.get('resolution') or "HD"
                # نختار الروابط التي تعمل مباشرة (فيديو وصوت معا)
                if f.get('vcodec') != 'none' and f.get('acodec') != 'none':
                    if res not in seen_res:
                        available_qualities.append({
                            'res': res,
                            'url': f.get('url'),
                            'ext': f.get('ext', 'mp4')
                        })
                        seen_res.add(res)

            return render_template('index.html', 
                                 title=info.get('title', 'Video'), 
                                 qualities=available_qualities, 
                                 thumbnail=info.get('thumbnail'))
    except Exception as e:
        return f"<h3>حدث خطأ: الرابط قد يكون غير صحيح أو الفيديو خاص.</h3> <br> {str(e)}"

if __name__ == '__main__':
    app.run(debug=True)