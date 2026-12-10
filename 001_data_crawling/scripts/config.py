"""Shared settings for 001_data_crawling."""
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 001_data_crawling
DATA = os.path.join(HERE, "data")
RAW = os.path.join(DATA, "raw")

CUTOFF = "2026-12-09T23:59:59Z"  # population: PRs merged at or before this time (UTC); later events are ignored

# All repos crawled (12). Only the 9 in AGENTS form the population; the other 3 are crawled for the summary only.
REPOS = ["QwenLM/qwen-code", "google-gemini/gemini-cli", "OpenHands/OpenHands", "anomalyco/opencode",
         "aaif-goose/goose", "Kilo-Org/kilocode", "openai/codex", "cline/cline", "charmbracelet/crush",
         "Aider-AI/aider", "RooCodeInc/Roo-Code", "continuedev/continue"]
AGENTS = {"QwenLM/qwen-code": "Qwen Code", "google-gemini/gemini-cli": "Gemini CLI", "OpenHands/OpenHands": "OpenHands",
          "anomalyco/opencode": "opencode", "aaif-goose/goose": "Goose", "Kilo-Org/kilocode": "Kilo Code",
          "openai/codex": "Codex CLI", "cline/cline": "Cline", "charmbracelet/crush": "Crush"}
key = lambda repo, n: f"{repo.replace('/', '__')}__{n}"
