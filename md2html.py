import markdown
import argparse
from pathlib import Path
from markdown.treeprocessors import Treeprocessor
from markdown.extensions import Extension
from markdown.inlinepatterns import InlineProcessor
import shutil
from xml.etree import ElementTree as etree
from bs4 import BeautifulSoup
import subprocess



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
    saved_dir = f"./blogs/{file_name}.html"
    print(f"Saved to {saved_dir}")

    return file_name, saved_dir

def add_blog_link(blog_name, blog_dir):
    # 1. Read the existing HTML file
    file_path = "index.html"
    with open(file_path, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file.read(), "html.parser")

    # 2. Find the target <div> (e.g., by id or class)
    target_div = soup.find("div", id="blog-list")

    if target_div:
        # Optional: Look for an existing <ul> inside the div, or create one if it doesn't exist
        ul = target_div.find("ul")
        if not ul:
            ul = soup.new_tag("ul")
            target_div.append(ul)

        # Check if the a tag with same href already exist
        exist_blog_tag = soup.find("a", href=blog_dir)
        if exist_blog_tag:
            print("This blog already existed. End.")
            return
        else:
            print("Adding the blog to the main page...")

        # 3. Create the new <li> and <a> tags
        new_li = soup.new_tag("li")
        new_link = soup.new_tag("a", href=blog_dir)
        new_link.string = blog_name

        # 4. Nest the <a> inside the <li>, and append the <li> to the <ul>
        new_li.append(new_link)
        ul.append(new_li)

        # 5. Write the updated HTML back to the file
        with open(file_path, "w", encoding="utf-8") as file:
            file.write(str(soup))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
                prog='MD2HTML',
                description='Convert md files to html files with my template',
                epilog='Text at the bottom of help')
    parser.add_argument('filename')
    args = parser.parse_args()
    
    blog_name, saved_dir = convert_to_html(args.filename)
    add_blog_link(blog_name, saved_dir)
    print(f"Done converting {blog_name} to html file!")

    try:
        subprocess.run(["git", "add", "."], check=True)
        subprocess.run(["git", "commit", "-m", "Add new blog"], check=True)
        subprocess.run(["git", "push", "origin", "main"], check=True)
        print("Successfully pushed to remote.")
    except subprocess.CalledProcessError as e:
        print(f"Git command failed: {e}")
