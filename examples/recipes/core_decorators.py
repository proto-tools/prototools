from prototools.core import (
    PLUGINS,
    RetryableError,
    banner,
    counter,
    debug,
    handle_error,
    inject,
    obsolete,
    register,
    repeat,
    retry,
    singleton,
    slow_down,
    timer,
)


@singleton
class ConfigurationManager:
    def __init__(self) -> None:
        self.host = "localhost"
        self.port = 8080
        self.retries = 3


def log_audit_trail() -> None:
    print("[AUDIT] Operation state captured.")


@register
def health_check() -> str:
    return "Status: OK"


@obsolete("use 'fetch_secure_telemetry()' instead")
def fetch_legacy_telemetry() -> str:
    return "legacy_data_v1"


@debug
@slow_down(seconds=0.2)
def execute_database_query(query_id: int, *, weight: float) -> float:
    return query_id * weight


@counter
def process_queue_item() -> None: ...


@inject(log_audit_trail, values=(), after=True)
@inject(log_audit_trail, values=(), after=False)
@repeat(n=3)
def dispatch_signal(signal_code: int) -> str:
    print(f"Dispatching signal {signal_code}...")
    return f"ACK-{signal_code}"


@retry(tries=3, default="fallback_payload", exceptions=RetryableError)
def poll_remote_service(attempt_tracker: list[int]) -> str:
    attempt_tracker[0] += 1
    if attempt_tracker[0] < 3:
        raise RetryableError("Service unavailable")
    return "Payload-Resolved"


@handle_error(message="Conversion Exception:", exceptions=(ValueError, TypeError))
def parse_configuration_value(raw_input: str) -> int:
    return int(raw_input)


@banner("SYSTEM ORCHESTRATION PIPELINE", width=60, style="double")
@timer(fg="green")
def run_pipeline() -> None:
    config_a = ConfigurationManager()
    config_b = ConfigurationManager()
    assert config_a is config_b
    print(f"Server Target: {config_a.host}:{config_a.port}")
    if plugin := PLUGINS.get("health_check"):
        print(f"Plugin Registry -> {plugin()}")
    query_result = execute_database_query(42, weight=1.5)
    print(f"Query Result: {query_result}")
    process_queue_item()
    process_queue_item()
    print(f"Queue Executions: {process_queue_item.calls}")
    ack_response = dispatch_signal(100)
    print(f"Signal Acknowledgment: {ack_response}")
    tracker = [0]
    service_result = poll_remote_service(tracker)
    print(f"Polling Result: {service_result}")
    valid_parse = parse_configuration_value("500")
    invalid_parse = parse_configuration_value("invalid_int")
    print(f"Parsed Outputs -> Valid: {valid_parse}, Invalid: {invalid_parse}")
    legacy_output = fetch_legacy_telemetry()
    print(f"Legacy Output: {legacy_output}")


if __name__ == "__main__":
    run_pipeline()
