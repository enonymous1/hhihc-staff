"""Training overview: fictional courses/records, Admin/Supervisor only."""

from __future__ import annotations

from flask import Blueprint, abort, render_template

from hhihc_staff.auth import is_privileged
from hhihc_staff.helpers import get_current_user, login_required
from hhihc_staff.training import training_overview

bp = Blueprint("training", __name__)


@bp.route("/training")
@login_required
def training():
    user = get_current_user()
    if not is_privileged(user["role"]):
        abort(403, "Admin or Supervisor only")
    courses, records = training_overview()
    return render_template("training.html", user=user, courses=courses, records=records)
