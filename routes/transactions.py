from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models import Transaction
from datetime import datetime, date

transactions = Blueprint('transactions', __name__)

CATEGORIES = ['Makanan & Minuman', 'Transport', 'Belanja', 'Hiburan', 'Kesehatan', 'Pendidikan', 'Tagihan', 'Gaji', 'Freelance', 'Lainnya']

@transactions.route('/dashboard')
@login_required
def index():
    user_transactions = Transaction.query.filter_by(user_id=current_user.id).order_by(Transaction.date.desc()).all()
    total_income = sum(t.amount for t in user_transactions if t.type == 'income')
    total_expense = sum(t.amount for t in user_transactions if t.type == 'expense')
    balance = total_income - total_expense
    
    expense_by_category = {}
    for t in user_transactions:
        if t.type == 'expense':
            expense_by_category[t.category] = expense_by_category.get(t.category, 0) + t.amount

    
    return render_template('dashboard.html',
        transactions=user_transactions[:5],
        total_income=total_income,
        total_expense=total_expense,
        balance=balance,
        chart_labels=list(expense_by_category.keys()),
        chart_values=list(expense_by_category.values())
    )

@transactions.route('/transactions', methods=['GET', 'POST'])
@login_required
def list_transactions():
    if request.method == 'POST':
        t = Transaction(
            user_id=current_user.id,
            type=request.form.get('type'),
            category=request.form.get('category'),
            amount=float(request.form.get('amount')),
            note=request.form.get('note', ''),
            date=datetime.strptime(request.form.get('date'), '%Y-%m-%d')
        )
        db.session.add(t)
        db.session.commit()
        flash('Transaksi berhasil ditambahkan!', 'success')
        return redirect(url_for('transactions.list_transactions'))

    page = request.args.get('page', 1, type=int)
    per_page = 10

    pagination = Transaction.query.filter_by(
        user_id=current_user.id
    ).order_by(Transaction.date.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return render_template('transactions.html',
        transactions=pagination.items,
        pagination=pagination,
        categories=CATEGORIES,
        now=date.today()
    )

@transactions.route('/transactions/delete/<int:id>')
@login_required
def delete_transaction(id):
    t = Transaction.query.get_or_404(id)
    if t.user_id != current_user.id:
        flash('Tidak diizinkan.', 'danger')
        return redirect(url_for('transactions.list_transactions'))
    db.session.delete(t)
    db.session.commit()
    flash('Transaksi dihapus.', 'success')
    return redirect(url_for('transactions.list_transactions'))