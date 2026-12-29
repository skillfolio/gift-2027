#!/usr/bin/env python3
"""
Генератор именных ссылок и новогодних поздравлений для 2027.skillfolio.ru.

Примеры использования:
  python3 generate_links.py "Алексей" "Елена" "Дмитрий"
  python3 generate_links.py --csv recipients.csv --out links_2027.csv
  python3 generate_links.py "Алексей" --ankii-promo ANKII5000 --sf-promo SKILL2027

Формат recipients.csv (UTF-8):
  name,ankii_promo,sf_promo
  Алексей,ANKII2027,SKILL2027
  Елена,,
"""

import argparse
import base64
import csv
import hashlib
import json
import sys


BASE_URL = "https://2027.skillfolio.ru/"


def make_serial(name: str) -> str:
    digest = hashlib.sha256(f"{name}:2027:skillfolio".encode("utf-8")).hexdigest()[:4].upper()
    return f"SF-2027-{digest}"


def build_link(name: str, ankii_promo: str = "", sf_promo: str = "", base_url: str = BASE_URL) -> tuple[str, str]:
    serial = make_serial(name)
    payload = {"n": name.strip(), "id": serial}
    if ankii_promo:
        payload["ap"] = ankii_promo.strip()
    if sf_promo:
        payload["sp"] = sf_promo.strip()

    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    token = base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")
    return f"{base_url.rstrip('/')}/?c={token}", serial


def build_message(name: str, link: str) -> str:
    return (
        f"{name},\n\n"
        f"Год выдался таким, что просто пожелать «счастья и здоровья» — это как написать в резюме "
        f"«стрессоустойчивость и работа в команде»: вроде принято, но уже не работает.\n\n"
        f"Мы в Скиллфолио и АНКИИ так не умеем. Мы за точность и живой смысл, поэтому вместо длинных "
        f"тостов сразу переходим к делу: пусть в 2027-м рядом будут люди на своих местах, решения "
        f"опираются на ясность, а на важные задачи всегда хватает сил.\n\n"
        f"Чтобы старт года был по-настоящему полезным, отправляем наш праздничный комплимент:\n"
        f"{link}\n\n"
        f"Внутри можно выбрать любой из двух подарков — сертификат на 5 000 ₽ на курс АНКИИ или "
        f"полный доступ к диагностике Скиллфолио (для себя, ребёнка или близкого). "
        f"Действует до 31 марта 2027. С наступающим!\n\n"
        f"С теплом,\n"
        f"команда и основатели Скиллфолио × АНКИИ"
    )


def main():
    parser = argparse.ArgumentParser(description="Генератор именных ссылок 2027.skillfolio.ru")
    parser.add_argument("names", nargs="*", help="Имена получателей")
    parser.add_argument("--csv", dest="csv_in", help="Путь к CSV с колонками name[,ankii_promo,sf_promo]")
    parser.add_argument("--out", dest="csv_out", help="Сохранить результат в CSV")
    parser.add_argument("--ankii-promo", default="", help="Общий или индивидуальный промокод АНКИИ")
    parser.add_argument("--sf-promo", default="", help="Общий или индивидуальный промокод Скиллфолио")
    parser.add_argument("--base-url", default=BASE_URL, help="Базовый URL (по умолчанию https://2027.skillfolio.ru/)")
    args = parser.parse_args()

    rows = []
    if args.csv_in:
        with open(args.csv_in, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for r in reader:
                name = (r.get("name") or "").strip()
                if not name:
                    continue
                ap = (r.get("ankii_promo") or args.ankii_promo).strip()
                sp = (r.get("sf_promo") or args.sf_promo).strip()
                rows.append((name, ap, sp))
    else:
        for name in args.names:
            rows.append((name.strip(), args.ankii_promo, args.sf_promo))

    if not rows:
        parser.print_help()
        sys.exit(1)

    results = []
    for name, ap, sp in rows:
        link, serial = build_link(name, ap, sp, args.base_url)
        msg = build_message(name, link)
        results.append({"name": name, "serial": serial, "link": link, "message": msg})

    if args.csv_out:
        with open(args.csv_out, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["name", "serial", "link", "message"])
            writer.writeheader()
            writer.writerows(results)
        print(f"Сохранено {len(results)} записей в {args.csv_out}")
    else:
        for item in results:
            print("=" * 60)
            print(f"Получатель: {item['name']} ({item['serial']})")
            print(f"Ссылка:     {item['link']}")
            print("-" * 60)
            print(item["message"])


if __name__ == "__main__":
    main()
