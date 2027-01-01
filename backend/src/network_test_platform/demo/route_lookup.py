"""Run fixed route lookups and package the result for a single demo run."""

from io import BytesIO
from ipaddress import IPv4Address, IPv4Network
from typing import Literal
from uuid import UUID
from zipfile import ZIP_DEFLATED, ZipFile

from pydantic import BaseModel


class Testcase(BaseModel):
    id: str
    name: str
    description: str


TESTCASES = {
    "synthetic-route-lookup": Testcase(
        id="synthetic-route-lookup",
        name="Route lookup",
        description="Check longest-prefix matching against a synthetic IPv4 routing table.",
    ),
    "synthetic-missing-route": Testcase(
        id="synthetic-missing-route",
        name="Route lookup with a missing route",
        description="A fixture with a missing route demonstrates a failing check and its archive.",
    ),
}


class Check(BaseModel):
    destination: str
    expected_route: str | None
    matched_route: str | None
    passed: bool


class Result(BaseModel):
    run_id: UUID
    testcase_id: str
    verdict: Literal["passed", "failed", "errored"]
    checks: list[Check]


def run_testcase(run_id: UUID, testcase_id: str) -> Result:
    routes = [IPv4Network("192.0.2.0/24")]
    if testcase_id == "synthetic-route-lookup":
        routes.append(IPv4Network("192.0.2.128/25"))
    examples = [
        ("192.0.2.42", "192.0.2.0/24"),
        ("192.0.2.200", "192.0.2.128/25"),
        ("198.51.100.10", None),
    ]
    checks = []
    for destination, expected in examples:
        address = IPv4Address(destination)
        route = max(
            (network for network in routes if address in network),
            key=lambda network: network.prefixlen,
            default=None,
        )
        matched_route = str(route) if route is not None else None
        checks.append(
            Check(
                destination=destination,
                expected_route=expected,
                matched_route=matched_route,
                passed=matched_route == expected,
            )
        )

    return Result(
        run_id=run_id,
        testcase_id=testcase_id,
        verdict="passed" if all(check.passed for check in checks) else "failed",
        checks=checks,
    )


def generate_archive(result: Result) -> bytes:
    checks = result.checks
    passed = sum(check.passed for check in checks)
    lines = [
        "Synthetic route lookup",
        f"Run {result.run_id}",
        f"Verdict: {result.verdict}",
        "",
        "An error stopped the testcase before it could report checks."
        if result.verdict == "errored"
        else f"{passed} of {len(checks)} checks passed.",
        "",
        *(
            f"{'PASS' if check.passed else 'FAIL'}  {check.destination}"
            f"  expected {check.expected_route or 'no route'}"
            f"  matched {check.matched_route or 'no route'}"
            for check in checks
        ),
    ]
    buffer = BytesIO()
    with ZipFile(buffer, "w", compression=ZIP_DEFLATED) as archive:
        archive.writestr("report.txt", "\n".join(lines) + "\n")
        archive.writestr("result.json", result.model_dump_json(indent=2))
    return buffer.getvalue()
