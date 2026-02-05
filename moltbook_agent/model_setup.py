import sys
import ollama
import config


def list_model_names() -> list[str]:
    try:
        data = ollama.list()
        if isinstance(data, dict) and "models" in data:
            return [m.get("name") for m in data["models"] if m.get("name")]
        if isinstance(data, list):
            return [m.get("name") for m in data if isinstance(m, dict) and m.get("name")]
    except Exception as e:
        print(f"Error listing Ollama models: {e}")
    return []


def is_installed(target: str, installed: list[str]) -> bool:
    candidates = {target, f"{target}:latest"}
    installed_set = set(installed)
    return any(c in installed_set for c in candidates)


def ensure_model(model_name: str) -> bool:
    installed = list_model_names()
    if is_installed(model_name, installed):
        print(f"Model already present: {model_name}")
        return True

    print(f"Pulling model: {model_name}")
    try:
        # Stream progress for visibility
        for chunk in ollama.pull(model=model_name, stream=True):
            status = chunk.get("status")
            if status:
                print(status)
        print(f"Completed pull: {model_name}")
        return True
    except Exception as e:
        print(f"Failed to pull {model_name}: {e}")
        return False


def main() -> int:
    gen_ok = ensure_model(config.GENERATION_MODEL)
    emb_ok = ensure_model(config.EMBEDDING_MODEL)
    return 0 if (gen_ok and emb_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
