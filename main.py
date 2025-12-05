from typing import Callable, Protocol, Any
from dataclasses import dataclass


class Output(Protocol):
    def send_text(self, message: str) -> None: ...


class Node(Protocol):
    output: Output

    def execute(self) -> None: ...


class Container:
    def __init__(self) -> None:
        self.providers: dict[Any, Callable[[], Any]] = {}

    def register(self, key: Any, factory: Callable[[], Any]):
        self.providers[key] = factory

    def resolve(self, key: Any) -> Any:
        p = self.providers[key]
        return p()


class Orchestrator:
    def __init__(self, container: Container) -> None:
        self.container = container

    def inject(self, node: Node) -> None:
        if hasattr(node, "output"):
            node.output = self.container.resolve(Output)

    def run(self, begin: Node) -> None:
        self.inject(begin)
        begin.execute()


class CliOutput:
    def send_text(self, message: str) -> None:
        print(message)


class SendMessageNode:
    def __init__(self) -> None:
        self.output: Output = None  # to be injected

    def execute(self) -> None:
        self.output.send_text("Hello from SendMessageNode!")


if __name__ == "__main__":
    container = Container()
    container.register(Output, lambda: CliOutput())

    orchestrator = Orchestrator(container)

    start_node = SendMessageNode()

    orchestrator.run(begin=start_node)
