from marshmallow import Schema, fields, validate, validates, ValidationError
from models.task import TaskStatus, TaskPriority, TaskCategory


class CreateTaskSchema(Schema):
    title = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=200),
        error_messages={"required": "Title is required."},
    )
    description = fields.Str(load_default=None, allow_none=True)
    priority = fields.Str(
        load_default=TaskPriority.MEDIUM,
        validate=validate.OneOf(TaskPriority.ALL, error="Invalid priority value."),
    )
    status = fields.Str(
        load_default=TaskStatus.PENDING,
        validate=validate.OneOf(TaskStatus.ALL, error="Invalid status value."),
    )
    category = fields.Str(
        load_default=TaskCategory.WORK,
        validate=validate.OneOf(TaskCategory.ALL, error="Invalid category value."),
    )
    due_date = fields.Date(load_default=None, allow_none=True, format="%Y-%m-%d")

    @validates("title")
    def validate_title(self, value):
        if not value.strip():
            raise ValidationError("Title cannot be blank or whitespace only.")


class UpdateTaskSchema(Schema):
    title = fields.Str(validate=validate.Length(min=1, max=200))
    description = fields.Str(allow_none=True)
    priority = fields.Str(
        validate=validate.OneOf(TaskPriority.ALL, error="Invalid priority value.")
    )
    status = fields.Str(
        validate=validate.OneOf(TaskStatus.ALL, error="Invalid status value.")
    )
    category = fields.Str(
        validate=validate.OneOf(TaskCategory.ALL, error="Invalid category value.")
    )
    due_date = fields.Date(allow_none=True, format="%Y-%m-%d")

    @validates("title")
    def validate_title(self, value):
        if value is not None and not value.strip():
            raise ValidationError("Title cannot be blank or whitespace only.")
