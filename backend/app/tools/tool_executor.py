import logging

from sqlalchemy.exc import SQLAlchemyError

from backend.app.tools.tool_registry import ToolRegistry
from backend.app.tools.tool_request_validator import ToolRequestValidator
from backend.app.tools.tool_authorization import ToolAuthorization

from backend.app.services.approval_service import consume_approval


logger = logging.getLogger(__name__)


class SecureToolExecutor:
    """
    Securely validates, authorizes and executes registered tools.

    Approval tokens must be issued by a trusted backend interface
    after explicit user confirmation. The AI model must never
    receive or generate approval tokens.
    """

    def __init__(self, registry: ToolRegistry):
        self.registry = registry

        self.validator = ToolRequestValidator(registry)
        self.authorization = ToolAuthorization(registry)

    def execute(
        self,
        db,
        user_id: int,
        tool_name: str,
        arguments: dict,
        approval_token: str | None = None,
    ) -> dict:

        # 1. Validate authenticated user identity.
        if type(user_id) is not int or user_id <= 0:
            return {
                "status": "denied",
                "message": "Invalid user identity.",
            }

        # 2. Validate tool existence and arguments.
        try:
            validated_arguments = self.validator.validate(
                tool_name,
                arguments,
            )

        except ValueError:
            return {
                "status": "invalid_request",
                "message": "The requested tool or arguments are invalid.",
            }

        # 3. Retrieve registered tool.
        tool = self.registry.get(tool_name)

        if tool is None:
            return {
                "status": "denied",
                "message": "Tool is not registered.",
            }

        # 4. Check current user permissions.
        try:
            authorization = self.authorization.authorize(
                db=db,
                user_id=user_id,
                tool_name=tool_name,
            )

        except (ValueError, SQLAlchemyError):
            db.rollback()

            return {
                "status": "denied",
                "message": "Authorization could not be verified.",
            }

        decision = authorization["decision"]

        if decision == "deny":
            return {
                "status": "denied",
                "message": "You do not have permission to execute this tool.",
            }

        # 5. If confirmation is required, verify the approval.
        if decision == "ask":

            if approval_token is None:
                return {
                    "status": "confirmation_required",
                    "message": "This action requires your approval.",
                    "tool_name": tool_name,
                    "requires_confirmation": True,
                }

            try:
                approved = consume_approval(
                    db=db,
                    token=approval_token,
                    user_id=user_id,
                    tool_name=tool_name,
                    arguments=validated_arguments,
                )

            except (ValueError, SQLAlchemyError):
                db.rollback()

                return {
                    "status": "denied",
                    "message": "Approval verification failed.",
                }

            if not approved:
                return {
                    "status": "denied",
                    "message": "Approval is invalid, expired or already used.",
                }

            # 6. Recheck permissions after consuming approval.
            # A previously granted approval must not override
            # a permission that has since been revoked.
            try:
                authorization = self.authorization.authorize(
                    db=db,
                    user_id=user_id,
                    tool_name=tool_name,
                )

            except (ValueError, SQLAlchemyError):
                db.rollback()

                return {
                    "status": "denied",
                    "message": "Authorization could not be reverified.",
                }

            if authorization["decision"] == "deny":
                return {
                    "status": "denied",
                    "message": "Permission was revoked before execution.",
                }

        elif decision != "allow":
            return {
                "status": "denied",
                "message": "Unrecognized authorization decision.",
            }

        # 7. Execute only the registered handler.
        try:
            result = tool.handler(**validated_arguments)

            return {
                "status": "success",
                "tool_name": tool_name,
                "result": result,
            }

        except Exception:
            # Do not expose internal exceptions, paths or credentials.
            logger.exception(
                "Tool execution failed: %s",
                tool_name,
            )

            return {
                "status": "execution_failed",
                "message": "The requested action could not be completed.",
            }