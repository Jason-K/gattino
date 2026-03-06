import sys
from pathlib import Path

from kitty.boss import Boss  # type: ignore

try:
    import src.config as config
    import src.model as model
    import src.parser as parser
    import src.system_utils as system_utils
    import src.ui as ui
except ModuleNotFoundError:
    # Allow running as a kitten from any working directory.
    script_dir = Path(__file__).resolve().parent
    if str(script_dir) not in sys.path:
        sys.path.insert(0, str(script_dir))
    import src.config as config
    import src.model as model
    import src.parser as parser
    import src.system_utils as system_utils
    import src.ui as ui


def main(args: list[str]) -> str:
    config_data = config.load_config()
    ui.print_intro()
    human_language_command = ui.print_input_line()

    if not human_language_command:
        return ""
    prompt = model.get_prompt(human_language_command)

    model_name = str(config_data.get("model", "codellama")).strip()
    ollama_path = str(config_data.get("ollama_path", "/usr/local/bin/ollama")).strip()
    model_output = system_utils.run_command(
        f"{ollama_path} run {model_name} --nowordwrap", input=prompt
    )
    command = parser.extract_first_code_block(model_output)
    return command


def handle_result(
    args: list[str], answer: str, target_window_id: int, boss: Boss
) -> None:
    command = answer.strip()
    if not command:
        print("Gattino did not receive a command from the model.", file=sys.stderr)
        return

    # Prefer the original target window, but fallback to active window if needed.
    window = boss.window_id_map.get(target_window_id) or boss.active_window
    if window is None:
        print("Gattino could not find a window to paste into.", file=sys.stderr)
        return

    window.paste_text(command)
