import markdown
import argparse
from pathlib import Path
from markdown.treeprocessors import Treeprocessor
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor
import shutil
from xml.etree import ElementTree as etree




class handlingImage(InlineProcessor):
    def __init__(self, pattern, md, source_dir):
        super().__init__(pattern, md)
        self.vault_dir = source_dir.parent
        print(f"Vault dir: {self.vault_dir}")
        self.destination_dir = Path("./blogs/images")
        self.destination_dir.mkdir(parents=True, exist_ok=True)

    def handleMatch(self, match, data):
        """Find all elements that match patterns of images in markdown"""

        # Get the image file name
        image_name = match.group(1)
        image_file = Path(image_name.replace("/", "\\"))

        # Find the correct path for the image
        possible_source_paths = [
            self.vault_dir / "Pasted images" / image_file,
            self.vault_dir / "6 - Pasted images" / image_file
        ]
        print(possible_source_paths)

        source_path = None
        for path in possible_source_paths:
            if path.is_file():
                source_path = path
                break

        if source_path:
            dest_path = self.destination_dir / image_file
            shutil.copy(source_path, dest_path)

            # Create img element
            img_element = etree.Element("img")
            img_element.set("src", f"./images/{image_file}")

            return img_element, match.start(0), match.end(0)


        return None,None,None

class MyExtension(Extension):
    def __init__(self, source_dir, **kwargs):
        super().__init__(**kwargs)
        self.source_dir = source_dir

    def extendMarkdown(self, md):
        pattern = r'(?i)!\[\[([^\]\r\n]+\.(?:png|jpe?g))\]\]'
        md.inlinePatterns.register(handlingImage(pattern, md, self.source_dir), 'handlingImage', 1)
    
def convert_to_html(file_path):

    print("Converting file to html...")
    # get the filename
    file_name = Path(file_path).stem

    # Read the Markdown file
    with open(file_path, "r", encoding="utf-8") as f:
        md_text = f.read()

    # Convert Markdown to an HTML fragment
    html_body = markdown.markdown(md_text, extensions=[MyExtension(Path(file_path).parent)])

    # Wrap with the main css
    head_section = """
    <head>
        <meta charset="UTF-8">
        <title>Nga Vu</title>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono&family=Monofett&display=swap" rel="stylesheet">
        <link rel="stylesheet" href="../main.css">
    </head>
    """
    full_html = f"""<!DOCTYPE html>
    <html>
    {
    head_section
    }
    <body>
    {html_body}
    </body>
    </html>"""

    # Save to an HTML file
    with open(f"./blogs/{file_name}.html", "w", encoding="utf-8") as f:
        f.write(full_html)

    print(f"Saved to ./blogs/{file_name}.html")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                prog='MD2HTML',
                description='Convert md files to html files with my template',
                epilog='Text at the bottom of help')
    parser.add_argument('filename')
    args = parser.parse_args()
    
    convert_to_html(args.filename)