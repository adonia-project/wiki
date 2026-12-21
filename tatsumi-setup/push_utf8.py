import sys
sys.stdout.reconfigure(encoding='utf-8')
import importlib.util

# Load and run push_article.py with custom args
spec = importlib.util.spec_from_file_location("push_article", r"B:\02_GIT CONNECTED\wiki\push_article.py")
mod = importlib.util.module_from_spec(spec)

# Set sys.argv before executing
sys.argv = [
    "push_article.py", "--allow-new",
    r"B:\02_GIT CONNECTED\wiki\articles\Nankō Port Town Line.mediawiki",
    r"B:\02_GIT CONNECTED\wiki\articles\Miyoshi Line.mediawiki"
]

spec.loader.exec_module(mod)
