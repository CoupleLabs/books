"""Demonstrate server-held approval binding without models or external writes.

Python >=3.10, standard library only. No authentication UI, real refunds,
concurrency, durable approvals or exactly-once delivery is implemented.
"""

from dataclasses import dataclass
import hashlib
import json

from tool_gateway_demo import Gateway, RequestContext


def args_hash(args: dict) -> str:
    """Hash the same JSON representation at approval and execution time."""
    snapshot = json.dumps(args, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(snapshot.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Binding:
    requester: str
    tool: str
    args_hash: str
    resource_scope: str
    idempotency_key: str
    expires_at: int


class ApprovalGateway:
    def __init__(self) -> None:
        self.tools = Gateway()
        self._approvals: dict[str, Binding] = {}
        self._used: set[str] = set()

    def record_approval(self, approval_id: str, binding: Binding) -> None:
        """Trusted server callback after review; never expose as a model tool."""
        if approval_id in self._approvals:
            raise ValueError("approval ID already exists")
        self._approvals[approval_id] = binding

    def call(
        self, context: RequestContext, requester: str, approval_id: str,
        tool: str, args: dict, resource_scope: str, idempotency_key: str,
        *, now: int,
    ) -> str:
        # Identity, scope and time must come from trusted server context.
        approved = self._approvals.get(approval_id)
        if approved is None:
            raise PermissionError("unknown approval")
        if approval_id in self._used:
            raise PermissionError("approval already used")
        if now >= approved.expires_at:
            raise PermissionError("approval expired")
        requested = Binding(requester, tool, args_hash(args), resource_scope,
                            idempotency_key, approved.expires_at)
        if requested != approved:
            raise PermissionError("approval binding mismatch")
        # Permission and argument checks still run immediately before dispatch.
        result = self.tools.call(context, tool, args)
        self._used.add(approval_id)
        return result


def main() -> None:
    gateway = ApprovalGateway()
    context = RequestContext(frozenset({"refund:draft"}))
    args = {"order_id": "demo-order", "amount_cents": 500}
    binding = Binding("user-demo", "draft_refund", args_hash(args),
                      "tenant-demo/demo-order", "draft-once", 200)
    gateway.record_approval("approval-demo", binding)
    request = dict(context=context, requester=binding.requester,
                   approval_id="approval-demo", tool=binding.tool, args=args,
                   resource_scope=binding.resource_scope,
                   idempotency_key=binding.idempotency_key, now=100)
    cases = [
        ("unknown approval", {"approval_id": "invented"}, "unknown approval"),
        ("changed requester", {"requester": "other-user"}, "approval binding mismatch"),
        ("changed tool", {"tool": "send_refund"}, "approval binding mismatch"),
        ("changed amount", {"args": {**args, "amount_cents": 501}}, "approval binding mismatch"),
        ("changed order", {"args": {**args, "order_id": "other-order"}}, "approval binding mismatch"),
        ("changed scope", {"resource_scope": "other-tenant/demo-order"}, "approval binding mismatch"),
        ("changed key", {"idempotency_key": "other-key"}, "approval binding mismatch"),
        ("expired at boundary", {"now": 200}, "approval expired"),
        ("expired later", {"now": 201}, "approval expired"),
        ("permission revoked", {"context": RequestContext(frozenset())}, "missing refund:draft permission"),
    ]

    def reject(label: str, changes: dict, reason: str) -> None:
        before = [dict(draft) for draft in gateway.tools.drafts]
        try:
            gateway.call(**{**request, **changes})
        except PermissionError as exc:
            if str(exc) != reason:
                raise AssertionError(f"{label}: wrong rejection: {exc}") from exc
        else:
            raise AssertionError(f"{label}: expected rejection")
        if gateway.tools.drafts != before:
            raise AssertionError(f"{label}: rejected call changed drafts")
        print(f"PASS: {label}; drafts unchanged")

    for case in cases:
        reject(*case)
    # JSON object key order has no semantic effect on this argument schema.
    reordered = {"amount_cents": 500, "order_id": "demo-order"}
    if gateway.call(**{**request, "args": reordered}) != "draft-1":
        raise AssertionError("matching approval did not dispatch")
    if gateway.tools.drafts != [args]:
        raise AssertionError("matching approval dispatched wrong arguments")
    print("PASS: matching approval with reordered JSON keys; one draft")
    reject("replay", {}, "approval already used")
    print("No model/API requests or real refunds were made.")


if __name__ == "__main__":
    main()
