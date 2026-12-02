# MATHCRYPT 7.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, and Modern Cryptography

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24540764.svg)](https://doi.org/10.5281/zenodo.24540764)

Автономна навчально-дослідницька платформа з **теорії чисел і криптографії** (центр — діофантові рівняння та алгоритм Евкліда). Працює повністю в браузері: без сервера й без збору даних. Інтерфейс — українською та англійською.

> **Статус:** дослідницьке/навчальне програмне забезпечення. Криптографічні демонстрації — *навчальні*; їх **не можна** використовувати для захисту реальних даних.

> **Версія 7.0.0 виправляє помилки версії 6.0.0.** Аудит версії 6.0.0 показав, що тест Міллера — Рабіна
> використовував 12 простих основ (2…37), але заявляв детерміновану межу для 13 основ (n < 3,3·10²⁴); складене число
> ψ₁₂ = 318 665 857 834 031 151 167 461 визначалося як просте. Цю та ще п’ять менших помилок (зокрема `primRoots(1)`)
> виправлено й описано в [`docs/research/MATHEMATICAL_ISSUES.md`](docs/research/MATHEMATICAL_ISSUES.md) та
> [`docs/research/phase4/BUGFIX_PRIMROOTS_REPORT.md`](docs/research/phase4/BUGFIX_PRIMROOTS_REPORT.md). Усі 248 вбудованих
> тестів 6.0.0 проходили на коді з цими помилками. Перевірка оракулами, незалежними за реалізацією (але написаними тим
> самим ШІ-асистентом), дослідження стратегій верифікації, експерименти зі складності та SAC/BIC — у
> [`docs/research/`](docs/research/); повторення — [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md). Порівняння з SymPy,
> PARI/GP, SageMath і перевірка доведень у Lean 4 **ще не виконані** — див.
> [`docs/research/phase4/REMAINING_BLOCKERS.md`](docs/research/phase4/REMAINING_BLOCKERS.md).
> DOI конкретної версії 7.0.0: PENDING (його призначить Zenodo під час депонування). Доти цитуйте concept DOI
> 10.5281/zenodo.24540764 (усі версії). DOI попередньої версії 6.0.0: 10.5281/zenodo.24540765.

## DOI на Zenodo та онлайн-платформа

| | |
|---|---|
| **Назва** | MATHCRYPT 7.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, and Modern Cryptography |
| **Автор** | Uzkykh, Mykyta (Узких Микита) |
| **Версія** | 7.0.0 (дата релізу: PENDING); попередня версія 6.0.0 — Zenodo, 25 листопада 2026 р. |
| **Тип ресурсу** | Software (програмне забезпечення) |
| **Видавець** | Zenodo |
| **DOI** | версія 7.0.0: PENDING · усі версії: [10.5281/zenodo.24540764](https://doi.org/10.5281/zenodo.24540764) · 6.0.0: [10.5281/zenodo.24540765](https://doi.org/10.5281/zenodo.24540765) |
| **Адреса DOI (усі версії)** | https://doi.org/10.5281/zenodo.24540764 |
| **Онлайн-платформа** | https://quiet-haupia-3167e1.netlify.app |

> **DOI наукового програмного забезпечення (усі версії):** [10.5281/zenodo.24540764](https://doi.org/10.5281/zenodo.24540764); DOI версії 7.0.0 — PENDING. Запис на Zenodo — це депонування програмного забезпечення, а не рецензована публікація.

У самій програмі клікабельний DOI-бейдж розміщено в шапці (головна сторінка), на Панелі, у вкладці **«Про програму»**, у **Центрі публікацій** та в нижній частині сайту — разом із кнопкою **Cite this software** (копіювання посилання у форматах APA, IEEE та BibTeX або завантаження файлу `.bib`).

## Можливості

* Діофантові рівняння: лінійні, ≥3 змінних, системи над ℤ (нормальні форми Сміта та Ерміта з перевіркою підстановкою), системи порівнянь, цілочисельна оптимізація в межах, рівняння Пелля, обмежений пошук для нелінійних рівнянь (чітко відокремлений від доведення відсутності розв’язків).
* Теорія чисел: Евклід, ланцюгові дроби, КТО, φ/μ/τ/σ, Міллер — Рабін, факторизація, доведення.
* Криптолабораторія: RSA, Діффі — Гелман, еліптичні криві, SHA-256/512, класичні шифри; ґратки (Гаусс, LLL).
* Квантова лабораторія (класичний симулятор), постквантова лабораторія (LWE, Module-LWE, NTT ML-KEM, Lamport).
* Статистика: Шапіро — Вілк, Манн — Вітні, Вілкоксон, Краскел — Волліс, ANOVA, bootstrap, регресії, потужність.
* Шість автоматичних експериментів із seed, наукові звіти A4 (PDF через друк браузера), пакети відтворюваності, архів, журнал, резервні копії.
* Карта дисциплін, дослідницька панель, режим захисту (7 хв), PWA.

## Запуск

* **З диска:** відкрийте `offline/mathcrypt.html` у сучасному браузері (інтернет не потрібен).
* **Онлайн:** https://quiet-haupia-3167e1.netlify.app
* **Власний хостинг:** завантажте всю папку `site/` (5 файлів) на статичний хостинг (наприклад, Netlify Drop) — `docs/NETLIFY.md`.
* **Тести:** вкладка «Автотести» або `node tests/t5.js site/index.html`.

## Чесний статус перевірки

Див. `docs/TEST_REPORT.md`. Тести пройдено лише в **Chromium**; Firefox і WebKit не перевірялися (недоступні в середовищі розробки).

## Як цитувати

Якщо ви використовуєте MATHCRYPT у своїй роботі, наведіть таке посилання. Машинозчитувані метадані — у файлі [`CITATION.cff`](CITATION.cff) (GitHub показує його як «Cite this repository»).

**APA (7-ме вид.)**

> Uzkykh, M. (2026). *MATHCRYPT 7.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, and Modern Cryptography* (Version 7.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.24540764

**IEEE**

> M. Uzkykh, “MATHCRYPT 7.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, and Modern Cryptography,” version 7.0.0, Zenodo, 2026. doi: 10.5281/zenodo.24540764.

**BibTeX**

```bibtex
@software{uzkykh_2026_24540764,
  author    = {Uzkykh, Mykyta},
  title     = {{MATHCRYPT 7.0: An Interactive Computational Research Platform for Diophantine Equations, Number Theory, and Modern Cryptography}},
  year      = {2026},
  publisher = {Zenodo},
  version   = {7.0.0},
  doi       = {10.5281/zenodo.24540764},
  url       = {https://doi.org/10.5281/zenodo.24540764}
}
```

## Ліцензія

| Матеріали | Ліцензія | Правовласник |
|---|---|---|
| Оригінальний програмний код MATHCRYPT (`source/`, `site/`, `offline/`, тестові скрипти, скрипт збирання) | [MIT](LICENSE) | © 2026 Mykyta Uzkykh |
| Оригінальна наукова документація та посібник користувача (`docs/`, файли README, CHANGELOG, CONTRIBUTING, SECURITY) | [CC BY 4.0](LICENSE-DOCS.md) | © 2026 Mykyta Uzkykh |
| Сторонні компоненти (three.js, шрифт Anton, інструменти розробки) | власні ліцензії | їхні автори — див. [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) |

Ліцензія MIT поширюється лише на оригінальний код MATHCRYPT і не змінює ліцензій сторонніх компонентів, які завантажуються з CDN під час роботи й не входять до цього репозиторію.
