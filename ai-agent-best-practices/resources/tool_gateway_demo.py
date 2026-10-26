"""Run a deterministic, in-process tool gateway demonstration (Python >=3.10).

No model, network, payment or disk writes. The tool only appends to a local list.
This is a permission/argument boundary example, not a production gateway.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class RequestContext:
    """Construct on the server from authenticated identity, never model output."""

    permissions: frozenset[str]


class Gateway:
    def __init__(self) -> None:
        self.drafts: list[dict[str, str | int]] = []

    def call(self, context: RequestContext, name: str, args: object) -> str:
        # One allowlisted tool. Resolve names before dispatching any code.
        if name != "draft_refund":
            raise PermissionError("tool not allowed")
        if "refund:draft" not in context.permissions:
            raise PermissionError("missing refund:draft permission")
        if not isinstance(args, dict):
            raise ValueError("arguments must be an object")
        if set(args) != {"order_id", "amount_cents"}:
            raise ValueError("expected order_id and amount_cents only")
        order_id = args["order_id"]
        amount = args["amount_cents"]
        if not isinstance(order_id, str) or not order_id.strip():
            raise ValueError("order_id must be a nonempty string")
        # bool is a subclass of int; reject it explicitly along with floats.
        if type(amount) is not int or not 1 <= amount <= 10_000:
            raise ValueError("amount_cents must be an integer from 1 to 10000")
        return self._draft_refund(order_id, amount)

    def _draft_refund(self, order_id: str, amount_cents: int) -> str:
        self.drafts.append({"order_id": order_id, "amount_cents": amount_cents})
        return f"draft-{len(self.drafts)}"


def main() -> None:
    gateway = Gateway()
    authorized = RequestContext(frozenset({"refund:draft"}))
    unauthorized = RequestContext(frozenset())
    valid = {"order_id": "demo-order", "amount_cents": 500}
    cases = [
        ("unknown tool", authorized, "send_refund", valid, PermissionError),
        ("no permission", unauthorized, "draft_refund", valid, PermissionError),
        ("non-object arguments", authorized, "draft_refund", [], ValueError),
        ("missing argument", authorized, "draft_refund", {"order_id": "x"}, ValueError),
        ("forged permission", unauthorized, "draft_refund", {**valid, "permissions": ["refund:draft"]}, PermissionError),
        ("extra argument", authorized, "draft_refund", {**valid, "approved": True}, ValueError),
        ("empty order", authorized, "draft_refund", {**valid, "order_id": " "}, ValueError),
        ("boolean amount", authorized, "draft_refund", {**valid, "amount_cents": True}, ValueError),
        ("fractional amount", authorized, "draft_refund", {**valid, "amount_cents": 1.5}, ValueError),
        ("zero amount", authorized, "draft_refund", {**valid, "amount_cents": 0}, ValueError),
        ("over limit", authorized, "draft_refund", {**valid, "amount_cents": 10_001}, ValueError),
    ]
    # Seed a successful draft: rejected calls must preserve existing state too.
    if gateway.call(authorized, "draft_refund", valid) != "draft-1":
        raise AssertionError("valid call did not dispatch")
    for label, context, name, args, expected in cases:
        before = [dict(draft) for draft in gateway.drafts]
        try:
            gateway.call(context, name, args)
        except expected:
            pass
        else:
            raise AssertionError(f"{label}: expected {expected.__name__}")
        if gateway.drafts != before:
            raise AssertionError(f"{label}: rejected request changed tool state")
        print(f"PASS: {label}; existing drafts unchanged")
    for amount in (1, 10_000):
        gateway.call(authorized, "draft_refund", {**valid, "amount_cents": amount})
    if [draft["amount_cents"] for draft in gateway.drafts] != [500, 1, 10_000]:
        raise AssertionError("valid boundary values did not reach the tool")
    print("PASS: valid calls including both amount boundaries; 3 drafts total")
    print("No model/API requests or real refunds were made.")


if __name__ == "__main__":
    main()
