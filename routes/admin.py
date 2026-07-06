from functools import wraps

from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from extensions import db
from models import Election, Candidate
from forms import ElectionForm, CandidateForm

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)
    return wrapped


@admin_bp.route("/")
@login_required
@admin_required
def dashboard():
    elections = Election.query.order_by(Election.start_date.desc()).all()
    stats = {
        "total_elections": len(elections),
        "active": len([e for e in elections if e.status == "active"]),
        "upcoming": len([e for e in elections if e.status == "upcoming"]),
        "closed": len([e for e in elections if e.status == "closed"]),
        "total_votes": sum(e.total_votes for e in elections),
    }
    return render_template("admin/dashboard.html", elections=elections, stats=stats)


@admin_bp.route("/elections/new", methods=["GET", "POST"])
@login_required
@admin_required
def create_election():
    form = ElectionForm()
    if form.validate_on_submit():
        if form.end_date.data <= form.start_date.data:
            flash("Voting close time must be after the opening time.", "danger")
            return render_template("admin/create_election.html", form=form)

        election = Election(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            created_by=current_user.id,
        )
        db.session.add(election)
        db.session.commit()
        flash("Election created. Now add candidates to the ballot.", "success")
        return redirect(url_for("admin.manage_election", election_id=election.id))

    return render_template("admin/create_election.html", form=form)


@admin_bp.route("/elections/<int:election_id>")
@login_required
@admin_required
def manage_election(election_id):
    election = Election.query.get_or_404(election_id)
    candidates = sorted(election.candidates, key=lambda c: c.vote_count, reverse=True)
    total = election.total_votes or 1
    return render_template(
        "admin/election_manage.html", election=election, candidates=candidates, total=total
    )


@admin_bp.route("/elections/<int:election_id>/candidates/new", methods=["GET", "POST"])
@login_required
@admin_required
def add_candidate(election_id):
    election = Election.query.get_or_404(election_id)
    form = CandidateForm()
    if form.validate_on_submit():
        candidate = Candidate(
            election_id=election.id,
            name=form.name.data.strip(),
            party=form.party.data.strip(),
            bio=form.bio.data.strip(),
            color=form.color.data,
        )
        db.session.add(candidate)
        db.session.commit()
        flash(f"{candidate.name} was added to the ballot.", "success")
        return redirect(url_for("admin.manage_election", election_id=election.id))

    return render_template("admin/add_candidate.html", form=form, election=election)


@admin_bp.route("/candidates/<int:candidate_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_candidate(candidate_id):
    candidate = Candidate.query.get_or_404(candidate_id)
    election_id = candidate.election_id
    if candidate.vote_count > 0:
        flash("Cannot remove a candidate who has already received votes.", "danger")
    else:
        db.session.delete(candidate)
        db.session.commit()
        flash("Candidate removed from the ballot.", "info")
    return redirect(url_for("admin.manage_election", election_id=election_id))
