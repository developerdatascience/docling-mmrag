from docling.document_converter import DocumentConverter

class DocumentInspector:
    def __init__(self):
        self.converter = DocumentConverter()


    def inspect(self, file_path):
        """
        Inspect the document at the given file path and return its metadata.
        Args:
            file_path(str): The path to the document file.
        """
        result = self.converter.convert(file_path)
        doc = result.document

        print("\nDOCUMENT SUMMARY")
        print(f"==============================")

        print("Text elements: ", len(doc.texts))
        print("Tables: ", len(doc.tables))
        print("Pictures: ", len(doc.pictures))
        print("Groups: ", len(doc.groups))
        print("Pages: ", len(doc.pages))

        print("\nDOCUMENT TREE")
        print(f"==============================")

        for item, level in doc.iterate_items():
            indent = "  " * level
            print(
                indent,
                item.label,
                getattr(item, "text", "")[:100]
            )

        return doc


if __name__ == "__main__":
    inspector = DocumentInspector()

    document = inspector.inspect("/Users/harendrakumar/Documents/pythonProjects/docling-mmrag/data/raw/embedded-images-tables.pdf")

