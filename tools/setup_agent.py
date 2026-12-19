from pathlib import Path
import shutil
root = Path(__file__).resolve().parents[1]
if __name__ == '__main__':
    shutil.copytree(root/'.agents/skills', root/'.claude/skills', dirs_exist_ok=True)
    print('Skills copied; review client discovery settings.')
