from fastapi import FastAPI, Form, HTTPException
from fastapi.responses import HTMLResponse
import os

app = FastAPI()

# 사용자가 정의한 RSA 키 및 초기 설정값
E_KEY = 17
D_KEY = 18053
N_MOD = 102941
ADMIN_PASSWORD = "4926"  # 기존 관리자 인증 코드
FILE_NAME = "suggestion.txt"

# ==========================================
# [학생용 인터페이스] 메인 화면 (HTML 리턴)
# ==========================================
@app.get("/", response_class=HTMLResponse)
def student_page():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>학생회 디지털 건의함</title>
        <style>
            body { font-family: -apple-system, sans-serif; padding: 20px; background-color: #f5f7fa; color: #333; margin: 0; }
            .card { background: white; padding: 25px; border-radius: 12px; box-shadow: 0 4px 10px rgba(0,0,0,0.08); max-width: 400px; margin: 50px auto; }
            h2 { color: #1e3c72; margin-top: 0; text-align: center; font-size: 22px; }
            p { font-size: 13px; color: #666; text-align: center; line-height: 1.5; }
            textarea { width: 100%; height: 120px; border: 1px solid #ccc; border-radius: 6px; padding: 10px; font-size: 16px; box-sizing: border-box; resize: none; margin-top: 10px; }
            button { width: 100%; background: #1e3c72; color: white; border: none; padding: 13px; border-radius: 6px; font-size: 16px; margin-top: 15px; cursor: pointer; font-weight: bold; }
            button:hover { background: #2a5298; }
        </style>
    </head>
    <body>
        <div class="card">
            <h2>📢 학생회 건의함</h2>
            <p>여러분의 소중한 의견을 들려주세요.<br>모든 건의사항은 <strong>RSA 암호화 알고리즘</strong>을 통해 안전하게 암호문으로 안전 저장됩니다.</p>
            <form action="/submit" method="post">
                <textarea name="text" placeholder="건의 내용을 자유롭게 적어주세요..." required></textarea>
                <button type="submit">🔒 안전하게 제출하기</button>
            </form>
        </div>
    </body>
    </html>
    """

# ==========================================
# [학생용 API] 건의사항 제출 및 RSA 암호화 처리
# ==========================================
@app.post("/submit")
def submit_suggestion(text: str = Form(...)):
    if not text.strip():
        return HTMLResponse("<script>alert('내용을 입력해주세요.'); history.back();</script>")
    
    # [기존 학생용 코드 핵심 로직 이식]
    encrypted_line = ""
    for char in text:
        # ord(i) ** e % n 연산
        encrypted_line += str((ord(char) ** E_KEY) % N_MOD) + " "
    
    # 텍스트 파일에 행 단위(줄바꿈)로 암호문 기록
    with open(FILE_NAME, "a", encoding="utf-8") as file:
        file.write(encrypted_line.strip() + "\n")
        
    return HTMLResponse("<script>alert('건의사항이 RSA 암호화 문장으로 안전하게 접수되었습니다!'); location.href='/';</script>")

# ==========================================
# [관리자 패널] 인증 및 복호화 대시보드 화면
# ==========================================
@app.get("/admin", response_class=HTMLResponse)
def admin_page(code: str = None):
    # 비밀번호 코드가 맞지 않거나 없을 경우 로그인 인증 창 출력
    if code != ADMIN_PASSWORD:
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>건의함 관리자 로그인</title>
            <style>
                body { font-family: sans-serif; padding: 20px; background-color: #fdf2f2; text-align: center; }
                .box { background: white; padding: 30px; border-radius: 8px; display: inline-block; box-shadow: 0 4px 6px rgba(0,0,0,0.05); margin-top: 100px; }
                input[type=password] { padding: 12px; font-size: 16px; border: 1px solid #ccc; border-radius: 4px; width: 220px; text-align: center; }
                input[type=submit] { background: #e74c3c; color: white; border: none; margin-top: 12px; cursor: pointer; width: 246px; font-weight: bold; padding: 12px; border-radius: 4px; font-size: 15px; }
            </style>
        </head>
        <body>
            <div class="box">
                <h3 style="color:#e74c3c; margin-top:0;">🔒 관리자 복호화 권한 인증</h3>
                <form action="/admin" method="get">
                    <input type="password" name="code" placeholder="관리자 코드를 입력하세요" required><br>
                    <input type="submit" value="인증 및 복호화 열람">
                </form>
            </div>
        </body>
        </html>
        """

    # [기존 관리자 코드 핵심 로직 이식] - 암호문 파일 복호화 프로세스
    suggestions = []
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r", encoding="utf-8") as file:
            for line in file:
                if not line.strip():
                    continue
                decrypted_text = ""
                # 스페이스 단위로 암호화된 숫자 분리 및 복호화 연산
                for val in line.split():
                    decrypted_text += chr((int(val) ** D_KEY) % N_MOD)
                suggestions.append(decrypted_text)
                
    # 대시보드 가독성을 위한 HTML 동적 변환
    list_items = "".join([f"<li style='padding:15px; border-bottom:1px solid #edf2f7; font-size:16px; color:#2d3748;'>📝 {s}</li>" for s in suggestions])
    if not list_items:
        list_items = "<li style='padding:30px; text-align:center; color:#a0aec0;'>현재 접수된 건의사항이 비어 있습니다.</li>"

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>건의함 관리자 패널</title>
        <style>
            body {{ font-family: sans-serif; padding: 20px; background-color: #f8fafc; margin: 0; }}
            .container {{ max-width: 600px; margin: 30px auto; background: white; border-radius: 10px; box-shadow: 0 4px 6px rgba(0,0,0,0.05); padding: 25px; }}
            h2 {{ color: #2c3e50; border-bottom: 3px solid #3182ce; padding-bottom: 12px; margin-top: 0; }}
            ul {{ list-style: none; padding: 0; margin: 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h2>📂 학생회 건의함 목록 (RSA 실시간 복호화 결과)</h2>
            <ul>
                {list_items}
            </ul>
            <button onclick="location.reload()" style="margin-top:20px; padding:10px 18px; background:#3182ce; color:white; border:none; border-radius:4px; cursor:pointer; font-weight:bold;">🔄 실시간 갱신</button>
            <button onclick="location.href='/admin'" style="margin-top:20px; margin-left:10px; padding:10px 18px; background:#e2e8f0; color:#4a5568; border:none; border-radius:4px; cursor:pointer;">🔒 로그아웃</button>
        </div>
    </body>
    </html>
    """
