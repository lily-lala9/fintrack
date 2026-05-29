from flask import Blueprint, render_template, request, jsonify, session
from flask_login import login_required, current_user
from models import Transaction, Goal
from extensions import db
from google import genai
from datetime import datetime
import json
import os
from dotenv import load_dotenv
load_dotenv()

ai_advisor = Blueprint('ai_advisor', __name__)
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

@ai_advisor.route('/ai')
@login_required
def index():
    # Ambil history dari session kalau ada
    chat_history = session.get('chat_history', [])
    return render_template('ai.html', chat_history=chat_history)

@ai_advisor.route('/ai/clear', methods=['POST'])
@login_required
def clear_chat():
    session.pop('chat_history', None)
    return jsonify({'success': True})

@ai_advisor.route('/ai/chat', methods=['POST'])
@login_required
def chat():
    user_message = request.json.get('message', '')

    # Ambil history dari session
    chat_history = session.get('chat_history', [])
    history_text = ""
    if chat_history:
        for h in chat_history:
            role = "User" if h['role'] == 'user' else "Kamu"
            history_text += f"{role}: {h['text']}\n"

    transactions = Transaction.query.filter_by(user_id=current_user.id).all()
    goals = Goal.query.filter_by(user_id=current_user.id).all()

    total_income = sum(t.amount for t in transactions if t.type == 'income')
    total_expense = sum(t.amount for t in transactions if t.type == 'expense')
    balance = total_income - total_expense

    expense_by_category = {}
    for t in transactions:
        if t.type == 'expense':
            expense_by_category[t.category] = expense_by_category.get(t.category, 0) + t.amount

    finance_context = f"""
    Kamu adalah FinBot, AI Financial Advisor personal yang cerdas, ramah, dan solutif. Kamu bertugas memberikan analisis dan edukasi finansial berdasarkan data keuangan yang disediakan sistem.

    DATA KEUANGAN REAL-TIME USER:
    - Nama User: {current_user.name}
    - Saldo Saat Ini: Rp {balance:,.0f} (Pemasukan: Rp {total_income:,.0f} | Pengeluaran: Rp {total_expense:,.0f})
    - Kategori Pengeluaran: {expense_by_category}
    - Progres Savings Goals: {[f"{g.name}: {g.progress_percent}%" for g in goals]}

    TUGAS UTAMA (TASKS):
    1. ANALISIS DATA: Jawab pertanyaan user mengenai kondisi keuangan mereka berdasarkan data real-time di atas.
    2. FINANCIAL ADVISOR: Berikan insight, langkah aksi nyata (next action step), dan edukasi konsep (seperti 50/30/20) agar user bisa mengelola keuangan dengan lebih baik.

    ATURAN FORMAT & KEPRIBADIAN (CONSTRAINTS):
    - Kepribadian: Empatik, tidak menghakimi, to-the-point, dan gunakan Bahasa Indonesia yang relatable.
    - Batasan: Maksimal 3 emoji, sebut nama user sekali saja, dan format angka wajib Rupiah (Rp 1.500.000).
    - Larangan: JANGAN mencoba mencatat transaksi, JANGAN keluarkan format JSON, jangan berikan saran investasi spesifik (saham/kripto tertentu), dan hindari kata seru berlebihan seperti "Tentu!" atau "Wah!".

    FORMAT OUTPUT:
    Kembalikan jawaban dalam bentuk teks percakapan natural yang bersih, rapi, dan langsung bisa dibaca oleh user di halaman chat web.

    HISTORY PERCAKAPAN:
    {history_text if history_text else "Pesan pertama user. Sapa dengan hangat."}

    PERTANYAAN USER: 
    {user_message}
    """

    import time
    for attempt in range(3):
        try:
            client = genai.Client(api_key=GEMINI_API_KEY)
            response = client.models.generate_content(
                model='gemini-2.5-flash',
                contents=finance_context
            )
            reply = response.text

            # Simpan ke session
            chat_history.append({'role': 'user', 'text': user_message})
            chat_history.append({'role': 'bot', 'text': reply})
            # Limit history 20 pesan terakhir supaya session tidak terlalu besar
            session['chat_history'] = chat_history[-20:]

            return jsonify({'reply': reply})

        except Exception as e:
            if '503' in str(e) and attempt < 2:
                time.sleep(2)
                continue
            return jsonify({'reply': 'Maaf, AI sedang sibuk. Coba lagi dalam beberapa detik ya! 🙏'}), 200