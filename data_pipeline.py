from abc import ABC, abstractmethod
from typing import Any, Protocol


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

    def get_remaining(self) -> int:
        return len(self._storage)

    def get_total(self) -> int:
        return self.get_remaining() + self._rank

    def output(self) -> tuple[int, str]:
        item = self._storage.pop(0)  # remove oldest thing
        rank = self._rank
        self._rank += 1
        return (rank, item)


class NumericProcessor(DataProcessor):
    def validate(self, data: Any) -> bool:
        if isinstance(data, list):  # isinstance is a True/False
            return all(isinstance(x, (int, float)) for x in data)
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


class ExportPlugin(Protocol):
    def process_output(self, data: list[tuple[int, str]]) -> None:
        pass


class CSVExport(ExportPlugin):
    def process_output(self, data: list[tuple[int, str]]) -> None:
        print("CSV Output:")
        print(",".join(value for _, value in data))


class JSONExport(ExportPlugin):  # format it like a dict
    def process_output(self, data: list[tuple[int, str]]) -> None:
        print("JSON Output:")
        pieces = ", ".join(f'"item_{rank}": "{value}"' for rank, value in data)
        print(f"{{{pieces}}}")


class DataStream:
    def __init__(self) -> None:
        self._processors: list[DataProcessor] = []

    def register_processor(self, proc: DataProcessor) -> None:
        self._processors.append(proc)

    def process_stream(self, stream: list[Any]) -> None:
        for element in stream:
            handled = False  # default to false
            for proc in self._processors:
                if proc.validate(element):
                    proc.ingest(element)
                    handled = True
                    break
            if not handled:
                print("DataStream error - "
                      f"Can't process element in stream: {element}")

    def print_processors_stats(self) -> None:
        print("== DataStream statistics ==")
        if not self._processors:  # if processor list is empty
            print("No processor found, no data")
        else:
            for proc in self._processors:
                # type(object). object name. replace with 'name' Processor
                name = type(proc).__name__.replace("Processor", " Processor")
                print(f"{name}: total {proc.get_total()} items processed,"
                      f" remaining {proc.get_remaining()} on processor")

    # hand the processors data to the plug in
    def output_pipeline(self, nb: int, plugin: ExportPlugin) -> None:
        for proc in self._processors:
            tray: list[tuple[int, str]] = []
            for _ in range(nb):
                if proc.get_remaining() == 0:  # if there are no more proc
                    break
                tray.append(proc.output())  # append to tray to pass the data
            plugin.process_output(tray)


def main() -> None:
    print("=== Code Nexus - Data Pipeline ===")
    print()
    print("Initialize Data Stream...")
    print()
    stream = DataStream()
    stream.print_processors_stats()
    print()

    print("Registering Processors")
    print()
    stream.register_processor(NumericProcessor())
    stream.register_processor(TextProcessor())
    stream.register_processor(LogProcessor())

    batch: list[Any] = [
        "Hello world",
        [3.14, -1, 2.71],
        [{"log_level": "WARNING",
          "log_message": "Telnet access! Use ssh intstead"},
         {"log_level": "INFO", "log_message": "User wil is connected"}],
        42,
        ["Hi", "five"]
    ]
    print(f"Send first batch of data on stream: {batch}")
    stream.process_stream(batch)
    print()
    stream.print_processors_stats()
    print()

    print("Send 3 processed data from each processor to a CSV plugin:")
    stream.output_pipeline(3, CSVExport())
    print()
    stream.print_processors_stats()
    print()

    batch2: list[Any] = [
        21,
        ["I love AI", "LLMs are wonderful", "Stay healthy"],
        [{"log_level": "ERROR", "log_message": "500 server crash"},
         {"log_level": "NOTICE",
         "log_message": "Certificate expires in 10 days"}],
        [32, 42, 64, 84, 128, 168],
        "World hello"
    ]
    print(f"Send another batch of data: {batch2}")
    stream.process_stream(batch2)
    print()
    stream.print_processors_stats()
    print()

    print("Send 5 processed data from each processor to a JSON plugin:")
    stream.output_pipeline(5, JSONExport())
    print()
    stream.print_processors_stats()


if __name__ == "__main__":
    main()
