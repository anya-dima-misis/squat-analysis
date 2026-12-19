# Оценка техники приседаний по видео

Учебный проект по компьютерному зрению. Исследуем, как по позе человека определить две ошибки при приседании — сведение коленей и недостаточную глубину.

| Материал | Файлы |
| --- | --- |
| **Статья** | [Читать PDF](article.pdf) · [Исходный текст LaTeX](article.tex) |
| Версия статьи из документации проекта | [Читать PDF](project/docs/squat-analysis-article.pdf) |
| **Проект** | [Код, модели, эксперименты, отчёты и демо](project/) |

## Сборка статьи

[GitHub Actions → Build](https://github.com/anya-dima-misis/squat-analysis/actions/workflows/build.yml) собирает `article.tex` при каждом push и при проверке pull request. Для ручной сборки выберите **Run workflow** и ветку `main`. В разделе **Artifacts** успешного запуска доступен файл `article.pdf` без ZIP-архива.

## Работа с проектом

[Инструкция по запуску](project/README.md) · [Демо с камерой телефона](project/README.md#демо-с-камерой-телефона) · [Дневник экспериментов](project/experiments/README.md#handoff-current) · [Сводка результатов](project/experiments/comparison.csv)

Все пути и команды в документации проекта даны относительно `project/`. Из корня репозитория перейдите в этот каталог.

```bash
cd project
```

Если окружение `.venv` уже создано в корне репозитория, после перехода активируйте его командой `source ../.venv/bin/activate`.

Для сборки демо из GitHub в [Dokploy](project/deploy/dokploy/README.md) укажите `project/deploy/dokploy/Dockerfile` в **Dockerfile Path** и `project` в **Docker Context Path** при **Build Path** `/`.
