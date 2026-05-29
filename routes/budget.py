from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models import Budget
from datetime import datetime

budget = Blueprint('budget', __name__)

CATEGORIES = ['Makanan & Minuman', 'Transport', 'Belanja', 'Hiburan', 
              'Kesehatan', 'Pendidikan', 'Tagihan', 'Lainnya']

@budget.route('/budget', methods=['GET', 'POST'])
@login_required
def index():
    now = datetime.now()
    if request.method == 'POST':
        category = request.form.get('category')
        limit = float(request.form.get('limit_amount'))
        month = int(request.form.get('month', now.month))
        year = int(request.form.get('year', now.year))

        # Update kalau sudah ada, tambah baru kalau belum
        existing = Budget.query.filter_by(
            user_id=current_user.id,
            category=category,
        ).first()

        if existing:
            existing.limit_amount = limit
        else:
            b = Budget(
                user_id=current_user.id,
                category=category,
                limit_amount=limit,
                month=month,
                year=year
            )
            db.session.add(b)

        db.session.commit()
        flash('Budget berhasil disimpan!', 'success')
        return redirect(url_for('budget.index'))

    budgets = Budget.query.filter_by(
        user_id=current_user.id,
    ).all()

    return render_template('budget.html', budgets=budgets, 
                           categories=CATEGORIES, now=now)

@budget.route('/budget/delete/<int:id>')
@login_required
def delete_budget(id):
    b = Budget.query.get_or_404(id)
    if b.user_id != current_user.id:
        flash('Tidak diizinkan.', 'danger')
        return redirect(url_for('budget.index'))
    db.session.delete(b)
    db.session.commit()
    flash('Budget dihapus.', 'success')
    return redirect(url_for('budget.index'))