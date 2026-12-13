from pathlib import Path
from docling.document_converter import DocumentConverter


class DoclingProcessor:
    def __init__(self):
        self.converter = DocumentConverter()

    def convert_documents(self, file_path: str):
        """
        Convert documents in the specified file path using the DocumentConverter.
        
        Args:
            file_path(str):
                The path to the file or directory containing documents to be converted.
        """
        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(f"The specified path '{file_path}' does not exist.")

        result = self.converter.convert(file_path)

        return result.document

    def export_markdown(self, document):
        return document.export_to_markdown()
    