
from math import isfinite
from uuid import uuid4


class AlertEnricher:
    """Enrich correlated security alerts with risk and investigation context."""

    def __init__(self, risk_config):
        self.risk_config = risk_config

        required_sections = ["cpu", "file_activity", "severity"]

        for section in required_sections:
            if not isinstance(risk_config.get(section), dict):
                raise ValueError(
                    f"Missing or invalid risk scoring section: {section}"
                )

    @staticmethod
    def _valid_number(value):
        """Check whether a value is a finite number."""

        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and isfinite(value)
        )

    def _calculate_cpu_points(self, cpu_percent):
        """Calculate risk points based on average CPU usage."""

        rules = self.risk_config["cpu"]

        if cpu_percent >= rules["critical_threshold"]:
            return rules["critical_points"]

        if cpu_percent >= rules["high_threshold"]:
            return rules["high_points"]

        if cpu_percent >= rules["moderate_threshold"]:
            return rules["moderate_points"]

        return 0

    def _calculate_file_points(self, file_count):
        """Calculate risk points based on unique modified files."""

        rules = self.risk_config["file_activity"]

        if file_count >= rules["critical_threshold"]:
            return rules["critical_points"]

        if file_count >= rules["high_threshold"]:
            return rules["high_points"]

        if file_count >= rules["moderate_threshold"]:
            return rules["moderate_points"]

        return 0

    def _determine_severity(self, risk_score):
        """Convert the risk score into an investigation severity."""

        rules = self.risk_config["severity"]

        if risk_score >= rules["high_minimum"]:
            return "HIGH"

        if risk_score >= rules["medium_minimum"]:
            return "MEDIUM"

        return "LOW"

    def enrich(self, alert):
        """Add risk scoring and investigation context to a correlated alert."""

        if not isinstance(alert, dict):
            raise ValueError("Alert must be a dictionary.")

        cpu_percent = alert.get("average_cpu_percent")
        file_count = alert.get("unique_file_count")

        if not self._valid_number(cpu_percent) or cpu_percent < 0:
            raise ValueError("Alert contains an invalid CPU measurement.")

        if (
            not isinstance(file_count, int)
            or isinstance(file_count, bool)
            or file_count < 0
        ):
            raise ValueError("Alert contains an invalid file count.")

        cpu_points = self._calculate_cpu_points(cpu_percent)
        file_points = self._calculate_file_points(file_count)

        risk_score = cpu_points + file_points

        if not 0 <= risk_score <= 100:
            raise ValueError("Calculated risk score must be between 0 and 100.")

        severity = self._determine_severity(risk_score)

        risk_factors = []

        if cpu_points:
            risk_factors.append(
                f"Average CPU usage of {cpu_percent:.2f}% "
                f"contributed {cpu_points} points."
            )

        if file_points:
            risk_factors.append(
                f"{file_count} unique modified files "
                f"contributed {file_points} points."
            )

        if not risk_factors:
            risk_factors.append(
                "No configured CPU or file activity risk points were assigned."
            )

        investigation_recommendations = [
            "Inspect the process identity, executable path, and command line.",
            "Review endpoint telemetry for related process activity.",
            "Examine the modified-file timeline and affected files.",
            "Check whether the activity matches an authorised workload.",
        ]

        if alert.get("file_activity_attribution") == (
            "NOT_ATTRIBUTED_TO_PROCESS"
        ):
            investigation_recommendations.append(
                "Verify whether file activity is related to this process; "
                "current telemetry does not establish attribution."
            )

        enriched_alert = {
            **alert,
            "alert_id": uuid4().hex[:12],
            "risk_score": risk_score,
            "severity": severity,
            "risk_factors": risk_factors,
            "evidence_summary": (
                "Process-start, sustained-high-CPU, and rapid-file-"
                "modification signals were correlated. "
                "This is suspicious activity requiring investigation, "
                "not confirmation of ransomware."
            ),
            "investigation_recommendations": (
                investigation_recommendations
            ),
            "investigation_context": {
                "pid": alert.get("pid"),
                "process_create_time": alert.get("create_time"),
                "file_activity_attribution": alert.get(
                    "file_activity_attribution"
                ),
                "correlation_window_seconds": alert.get(
                    "correlation_window_seconds"
                ),
            },
        }

        return enriched_alert
