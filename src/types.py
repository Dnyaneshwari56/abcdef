from dataclasses import dataclass

@dataclass
class Document:
    id: str
    url: str
    title: str
    text: str
    source: str
