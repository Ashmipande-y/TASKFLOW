"""
Task Routes
===========
Thin HTTP layer. Each route:
  1. Parses the request
  2. Delegates to the service
  3. Returns a JSON response

No business logic lives here.
"""

import logging
from flask import Blueprint, request, jsonify
from services.task_service import (
    get_all_tasks,
    get_task_by_id,
    create_task,
    update_task,
    delete_task,
    ServiceError,
)

logger = logging.getLogger(__name__)
tasks_bp = Blueprint("tasks", __name__, url_prefix="/api/tasks")


def _error(code: str, message: str, status: int = 400):
    return jsonify({"error": code, "message": message}), status


@tasks_bp.route("", methods=["GET"])
def list_tasks():
    filters = {k: v for k, v in request.args.items() if k in ("status", "priority", "category", "search")}
    tasks = get_all_tasks(filters or None)
    return jsonify([t.to_dict() for t in tasks]), 200


@tasks_bp.route("/<int:task_id>", methods=["GET"])
def get_task(task_id):
    try:
        task = get_task_by_id(task_id)
    except ServiceError as exc:
        return _error(exc.code, exc.message, exc.status_code)
    return jsonify(task.to_dict()), 200


@tasks_bp.route("", methods=["POST"])
def create():
    data = request.get_json(silent=True)
    if data is None:
        return _error("INVALID_JSON", "Request body must be valid JSON.")
    try:
        task = create_task(data)
    except ServiceError as exc:
        return _error(exc.code, exc.message, exc.status_code)
    return jsonify(task.to_dict()), 201


@tasks_bp.route("/<int:task_id>", methods=["PATCH"])
def update(task_id):
    data = request.get_json(silent=True)
    if data is None:
        return _error("INVALID_JSON", "Request body must be valid JSON.")
    try:
        task = update_task(task_id, data)
    except ServiceError as exc:
        return _error(exc.code, exc.message, exc.status_code)
    return jsonify(task.to_dict()), 200


@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
def delete(task_id):
    try:
        delete_task(task_id)
    except ServiceError as exc:
        return _error(exc.code, exc.message, exc.status_code)
    return jsonify({"message": f"Task {task_id} deleted."}), 200
