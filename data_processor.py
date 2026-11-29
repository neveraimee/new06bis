from abc import ABC, abstractmethod
from typing import Any


class DataProcessor(ABC):
    def __init__(self) -> None:
        self._storage: list[str] = []
        self._rank: int = 0

    @abstractmethod
    def validate(self, data: Any) -> bool:
        pass

    @abstractmethod
    def ingest(self, data: Any) -> None:
        pass

    def output(self) -> tuple[int, str]:
        item = self._storage.pop(0)  # remove oldest thing
        rank = self._rank
        self._rank += 1
        return (rank, item)


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):  # isinstance is a True/False
            return all(isinstance(x, (int, float)) and not isinstance(x, bool)
                       for x in data)
            # all = is everything True?

        return isinstance(data, (int, float))

    def ingest(self, data: int | float | list[int | float]) -> None:
        if not self.validate(data):  # reject non numeric
            raise ValueError("Improper numeric data")

        if isinstance(data, list):  # if in list
            for item in data:
                self._storage.append(str(item))
        else:
            self._storage.append(str(data))


class TextProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            return all(isinstance(x, (str)) for x in data)

        return isinstance(data, str)

    def ingest(self, data: str | list[str]) -> None:
        if not self.validate(data):
            raise ValueError("Improper text data")

        if isinstance(data, list):
            for item in data:
                self._storage.append(item)
        else:
            self._storage.append(data)


# log is a dict that has two str keys
class LogProcessor(DataProcessor):
    # is it a dict?
    # does it have log_level and log_message?
    # are its keys strings?

    def is_log(self, data: Any) -> bool:
        if not isinstance(data, dict):  # if not dict
            return False
        if "log_level" not in data or "log_message" not in data:
            return False
        return all(
            isinstance(x, str) and isinstance(y, str)
            # if both parts of dict are str
            for x, y in data.items()
        )

    def format_log(self, data: dict[str, str]) -> str:
        return f"{data['log_level']}: {data['log_message']}"

    def validate(self, data: Any) -> bool:
        if isinstance(data, list):
            # we still have to do the list check bc it can be a listdict
            return all(self.is_log(x) for x in data)

        return self.is_log(data)

    def ingest(self, data: dict[str, str] | list[dict[str, str]]) -> None:
        if not self.validate(data):
            raise ValueError("Improper log data")

        if isinstance(data, list):
            for item in data:
                self._storage.append(self.format_log(item))

        else:
            self._storage.append(self.format_log(data))


def main() -> None:
    print("=== Code Nexus - Data Processor ===")
    print()
    print("Testing Numeric Processor...")
    numeric = NumericProcessor()
    print(f"Trying to validate input '42': {numeric.validate(42)}")
    print(f"Trying to validate input 'Hello': {numeric.validate('Hello')}")
    print("Test invalid ingestion of string 'foo' without prior validation:")
    try:
        numeric.ingest("foo")
    except ValueError as e:
        print(f"Got exception: {e}")
    numbers: list[int | float] = [1, 2, 3, 4, 5]
    print("Processing data: [1, 2, 3, 4, 5]")
    numeric.ingest(numbers)
    print("Extracting 3 values...")
    for i in range(3):
        rank, value = numeric.output()
        print(f"Numeric value {rank}: {value}")

    print()
    print("Testing Text Processor...")
    text = TextProcessor()
    print(f"Trying to validate input '42': {text.validate(42)}")
    words = ["Hello", "Nexus", "World"]
    print(f"Processing data: {words}")
    text.ingest(words)

    print("Extracting 1 value...")
    rank, value = text.output()
    print(f"Text value {rank}: {value}")

    print()
    print("Testing Log Processor...")
    log = LogProcessor()
    print(f"Trying to validate input 'Hello': {log.validate('Hello')}")
    logs = [{'log_level': 'NOTICE', 'log_message': 'Connection to server'},
            {'log_level': 'ERROR', 'log_message': 'Unauthorized access!!'}]
    print(f"Processing data: {logs}")
    log.ingest(logs)

    print("Extracting 2 values...")
    for _ in range(2):
        rank, value = log.output()
        print(f"Log entry {rank}: {value}")


if __name__ == "__main__":
    main()
