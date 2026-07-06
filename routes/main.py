from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from extensions import db
from models import Election, Candidate, Vote

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    elections = Election.query.order_by(Election.start_date.desc()).all()
    active = [e for e in elections if e.status == "active"]
    upcoming = [e for e in elections if e.status == "upcoming"]
    return render_template("index.html", active=active, upcoming=upcoming)


@main_bp.route("/dashboard")
@login_required
def dashboard():
    if current_user.is_admin:
        return redirect(url_for("admin.dashboard"))

    elections = Election.query.order_by(Election.start_date.desc()).all()
    return render_template("dashboard.html", elections=elections)


@main_bp.route("/elections/<int:election_id>")
@login_required
def election_detail(election_id):
    election = Election.query.get_or_404(election_id)
    voted_record = Vote.query.filter_by(
        election_id=election.id, voter_id=current_user.id
    ).first()

    if election.status == "closed":
        return redirect(url_for("main.results", election_id=election.id))

    if voted_record:
        candidate = Candidate.query.get(voted_record.candidate_id)
        return render_template(
            "vote_receipt.html", election=election, vote=voted_record, candidate=candidate
        )

    if election.status == "upcoming":
        return render_template("election_detail.html", election=election, locked=True)

    return render_template("election_detail.html", election=election, locked=False)


@main_bp.route("/elections/<int:election_id>/vote/<int:candidate_id>", methods=["POST"])
@login_required
def cast_vote(election_id, candidate_id):
    election = Election.query.get_or_404(election_id)
    candidate = Candidate.query.get_or_404(candidate_id)

    if candidate.election_id != election.id:
        abort(400)

    if election.status != "active":
        flash("Voting is not currently open for this election.", "warning")
        return redirect(url_for("main.election_detail", election_id=election.id))

    already_voted = Vote.query.filter_by(
        election_id=election.id, voter_id=current_user.id
    ).first()
    if already_voted:
        flash("You have already cast your vote in this election.", "warning")
        return redirect(url_for("main.election_detail", election_id=election.id))

    vote = Vote(
        election_id=election.id,
        candidate_id=candidate.id,
        voter_id=current_user.id,
        receipt_code=Vote.generate_receipt(),
    )
    db.session.add(vote)
    db.session.commit()

    flash("Your vote has been recorded. Thank you for participating.", "success")
    return redirect(url_for("main.election_detail", election_id=election.id))


@main_bp.route("/elections/<int:election_id>/results")
def results(election_id):
    election = Election.query.get_or_404(election_id)
    if election.status == "upcoming":
        flash("Results are not available until voting begins.", "info")
        return redirect(url_for("main.index"))

    candidates = sorted(election.candidates, key=lambda c: c.vote_count, reverse=True)
    total = election.total_votes or 1
    return render_template(
        "results.html", election=election, candidates=candidates, total=total
    )
