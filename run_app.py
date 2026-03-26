import sys
import os
from pathlib import Path

# Add python/lib/site-packages to the path
current_dir = Path(__file__).parent.absolute()
site_packages = current_dir / "python" / "lib" / "site-packages"
sys.path.insert(0, str(site_packages))
sys.path.insert(0, str(current_dir / "python"))

# Add it to PYTHONPATH env var too for children
os.environ["PYTHONPATH"] = str(site_packages) + os.pathsep + os.environ.get("PYTHONPATH", "")

from streamlit.web import cli

if __name__ == "__main__":
    sys.argv = [
        "streamlit", "run", "app.py",
        "--server.port", "8501",
        "--server.address", "127.0.0.1",
        "--server.headless", "true",
        "--browser.gatherUsageStats", "false",
        "--server.enableCORS", "false",
        "--server.enableXsrfProtection", "false",
        "--theme.primaryColor", "#1F4E79",
        "--theme.backgroundColor", "#FFFFFF",
        "--theme.secondaryBackgroundColor", "#F0F2F6"
    ]
    cli.main()
