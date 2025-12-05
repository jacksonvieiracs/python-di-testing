from typing import Protocol, Any
import inspect

from .container import Container, ServiceScope


class Output(Protocol):
    def send_text(self, message: str) -> None: ...


class Node(Protocol):
    def execute(self, *args, **kwargs) -> None: ...


class Orchestrator:
    def __init__(self, container: Container) -> None:
        self.container = container

    def inject(self, node: Node) -> Any:
        fsignature = inspect.signature(node.execute)
        args = []

        if "output" in fsignature.parameters:
            output = self.container.resolve(Output)
            args.append(output)

        return args

    def run(self, begin: Node) -> None:
        args = self.inject(begin)
        begin.execute(*args)


class CliOutput:
    def send_text(self, message: str) -> None:
        print(message)


class SendMessageNode:
    def execute(self, output: Output) -> None:
        output.send_text("Hello from SendMessageNode!")


if __name__ == "__main__":
    container = Container()
    container.register(Output, lambda: CliOutput(), scope=ServiceScope.SINGLETON)

    orchestrator = Orchestrator(container)
    start_node = SendMessageNode()

    orchestrator.run(begin=start_node)
