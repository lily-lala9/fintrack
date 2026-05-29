from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from extensions import db
from models import Goal

goals = Blueprint('goals', __name__)

@goals.route('/goals', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        name = request.form.get('name')
        target = float(request.form.get('target_amount'))
        current = float(request.form.get('current_amount', 0))
        goal = Goal(
            user_id=current_user.id,
            name=name,
            target_amount=target,
            current_amount=current
        )
        db.session.add(goal)
        db.session.commit()
        flash('Goal berhasil ditambahkan!', 'success')
        return redirect(url_for('goals.index'))

    user_goals = Goal.query.filter_by(user_id=current_user.id).all()
    return render_template('goals.html', goals=user_goals)

@goals.route('/goals/update/<int:id>', methods=['POST'])
@login_required
def update_goal(id):
    goal = Goal.query.get_or_404(id)
    if goal.user_id != current_user.id:
        flash('Tidak diizinkan.', 'danger')
        return redirect(url_for('goals.index'))
    goal.current_amount = float(request.form.get('current_amount'))
    db.session.commit()
    flash('Goal diperbarui!', 'success')
    return redirect(url_for('goals.index'))

@goals.route('/goals/delete/<int:id>')
@login_required
def delete_goal(id):
    goal = Goal.query.get_or_404(id)
    if goal.user_id != current_user.id:
        flash('Tidak diizinkan.', 'danger')
        return redirect(url_for('goals.index'))
    db.session.delete(goal)
    db.session.commit()
    flash('Goal dihapus.', 'success')
    return redirect(url_for('goals.index'))