import os
import htmlmin
import logging
from bs4 import BeautifulSoup, Comment
from pathlib import Path
from typing import Optional, List, Dict
from utils.ConfigResolver import ConfigResolver
# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
class HTMLProcessor:
    def __init__(self, driver, config_resolver: Optional[ConfigResolver] = None):
        self.driver = driver
        self.config_resolver = config_resolver or ConfigResolver()
        self.base_path = Path("src/sites")
    def process_html(self, website: str) -> None:
        """Orchestrate the complete HTML processing workflow."""
        try:
            dump_file = self.dump_html(website)
            prettified_file = self.prettify_html(website, dump_file)
            clean_file = self.clean_html(website, prettified_file)
            for file_to_delete in [dump_file, prettified_file]:
                self.delete_dump(file_to_delete)
        except Exception as e:
            logger.error(f"HTML processing failed: {e}")
            raise
    def dump_html(self, website: str) -> Path:
        """Dump raw HTML content to file."""
        try:
            html_dump = self.driver.page_source
            html_dump = "\n".join(line for line in html_dump.splitlines() if line.strip())
            dump_folder = self._get_site_path(website) / "dumps"
            dump_folder.mkdir(parents=True, exist_ok=True)
            dump_file = dump_folder / "page_dump.html"
            dump_file.write_text(html_dump, encoding='utf-8')
            logger.info(f"Dumped HTML written to {dump_file}")
            return dump_file
        except Exception as e:
            logger.error(f"HTML dump failed: {e}")
            raise
    def prettify_html(self, website: str, input_file: Path) -> Path:
        """Format HTML for better readability."""
        try:
            raw_html = input_file.read_text(encoding='utf-8')
            soup = BeautifulSoup(raw_html, 'lxml')  # Using lxml parser for better performance
            prettified_html = soup.prettify()
            output_file = input_file.parent / "page_prettified.html"
            output_file.write_text(prettified_html, encoding='utf-8')
            logger.info(f"Prettified HTML written to {output_file}")
            return output_file
        except Exception as e:
            logger.error(f"HTML prettification failed: {e}")
            raise
    def clean_html(self, website: str, input_file: Path) -> Path:
        """Clean and minify HTML content."""
        try:
            # Load configuration with safety defaults
            config_path = f'sites/{website}'
            tags_to_remove = self.config_resolver.load_config('json', 'config.json',
                f'{config_path}/tags_to_remove') or []
            attrs_to_remove = self.config_resolver.load_config('json', 'config.json',
                f'{config_path}/attrs_to_remove') or []
            raw_html = input_file.read_text(encoding='utf-8')
            soup = BeautifulSoup(raw_html, 'lxml')
            # Perform cleanup operations
            self._remove_tags(soup, tags_to_remove)
            self._remove_attributes(soup, attrs_to_remove)
            self._remove_comments(soup)
            # Minify HTML
            minified_html = htmlmin.minify(
                str(soup),
                remove_empty_space=True,
                remove_comments=True,
                reduce_boolean_attributes=True,
                reduce_empty_attributes=True
            )
            # Save cleaned HTML
            output_file = self._get_site_path(website) / "page_clean.html"
            output_file.write_text(minified_html, encoding='utf-8')
            logger.info(f"Cleaned HTML written to {output_file}")
            return output_file
        except Exception as e:
            logger.error(f"HTML cleaning failed: {e}")
            raise
    def delete_dump(self, file_path: Path) -> None:
        """Safely remove temporary files."""
        try:
            if file_path.exists():
                file_path.unlink()
                logger.info(f"Deleted dump file: {file_path}")
        except Exception as e:
            logger.error(f"Error deleting file {file_path}: {e}")
    def _remove_tags(self, soup: BeautifulSoup, tags: List[str]) -> int:
        """Remove specified tags from the BeautifulSoup object."""
        count = 0
        for tag in tags:
            for element in soup.find_all(tag):
                element.decompose()
                count += 1
        logger.debug(f"Removed {count} tags")
        return count
    def _remove_attributes(self, soup: BeautifulSoup, attrs: List[str]) -> int:
        """Remove specified attributes from all elements."""
        count = 0
        for element in soup.find_all(True):
            for attr in attrs:
                if element.has_attr(attr):
                    del element[attr]
                    count += 1
        logger.debug(f"Removed {count} attributes")
        return count
    def _remove_comments(self, soup: BeautifulSoup) -> int:
        """Remove HTML comments from the document."""
        comments = soup.find_all(text=lambda text: isinstance(text, Comment))
        count = len(comments)
        for comment in comments:
            comment.extract()
        logger.debug(f"Removed {count} comments")
        return count
    def _get_site_path(self, website: str) -> Path:
        """Validate and return safe site path."""
        sanitized = website.replace("..", "").replace("/", "")  # Basic sanitization
        path = self.base_path / sanitized
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
        return path
