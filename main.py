import json
import time
from pathlib import Path

from employers import employers
from execute_queries import process_employers


def main():
    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    save_batch_size = 10

    for batch_number, start in enumerate(
        range(0, len(employers), save_batch_size),
        start=1,
    ):
        employer_batch = employers[start:start + save_batch_size]

        print(
            f"\n========== Batch {batch_number} =========="
        )
        print(f"Employers {start + 1}-{start + len(employer_batch)}")
        print(f"leng {len(employers)}")

        reports = process_employers(
            employer_ids=employer_batch,
            batch_size=10,      # Paralelismo interno
            wait_seconds=3,     # Espera entre batches internos
            max_workers=30,
        )

        output_file = output_dir / f"report_{batch_number:03d}_{time.time()}.json"

        with output_file.open("w", encoding="utf-8") as f:
            json.dump(
                [report.model_dump(mode="json", by_alias=True)
                 for report in reports],
                f,
                indent=2,
                ensure_ascii=False,
            )

        print(f"✔ Guardado {output_file}")
        print("\nProceso finalizado.")
        print(f"Se generaron {batch_number} archivos en '{output_dir}'.")


if __name__ == "__main__":
    main()
