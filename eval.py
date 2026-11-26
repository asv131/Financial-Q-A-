import json
import time
from qa import ask


def run():
    with open("eval_questions.json") as f:
        tests = json.load(f)

    passed = 0
    for t in tests:
        answer = ask(t["q"])
        ok = any(e.lower() in answer.lower() for e in t["expect"])
        passed += ok
        print(f"[{'PASS' if ok else 'FAIL'}] {t['q']}")
        if not ok:
            print("   got:", answer[:300].replace("\n", " "))
        time.sleep(2)   # be gentle with rate limits

    print(f"\nScore: {passed}/{len(tests)}")


if __name__ == "__main__":
    run()