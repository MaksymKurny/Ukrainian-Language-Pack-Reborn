"""Рахує слова в PO-файлі й записує прогрес перекладу в текстовий файл.

Використання: python progress.py ukrainian.po progress.txt
"""
import re
import sys

FIELD = re.compile(r'(msgctxt|msgid|msgstr)\s+"(.*)"$')
WORD = re.compile(r"\w[\w'’-]*")


def read_entries(path):
    """Повертає пари (оригінал, переклад) для всіх рядків, що мають msgctxt."""
    entries = []
    entry = field = None
    with open(path, encoding="utf-8-sig") as po:
        for line in po:
            line = line.strip()
            match = FIELD.match(line)
            if match:
                field, text = match.groups()
                if field == "msgctxt":
                    entry = {"msgid": "", "msgstr": ""}
                    entries.append(entry)
                elif entry is not None:
                    entry[field] = text
            elif line.startswith('"') and entry is not None and field in ("msgid", "msgstr"):
                entry[field] += line[1:-1]  # продовження багаторядкового тексту
            elif not line:
                entry = field = None
    return [(e["msgid"], e["msgstr"]) for e in entries]


def count_words(text):
    return len(WORD.findall(re.sub(r"\\[nrt]", " ", text)))


def main(po_path, out_path):
    total = translated = 0
    for source, translation in read_entries(po_path):
        words = count_words(source)
        total += words
        if translation:
            translated += words

    if total == 0:
        sys.exit(f"У файлі {po_path} не знайдено рядків, прогрес не оновлено")

    with open(out_path, "w", encoding="utf-8", newline="\n") as out:
        out.write(f"total={total}\ntranslated={translated}\n")
    print(f"Перекладено {translated} з {total} слів ({translated / total:.2%})")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
