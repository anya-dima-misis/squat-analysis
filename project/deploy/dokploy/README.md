# Демо REHAB26 в Dokploy

Dokploy собирает один контейнер с веб-интерфейсом и Python API. В примерах публичный адрес приложения — `https://squat.example.com`. Везде подставляйте свой домен. Для камеры нужен HTTPS с доверенным сертификатом. [Установка Dokploy на VPS](https://docs.dokploy.com/docs/core/installation), [доступ к камере в браузере](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)

## 1. Подготовьте домен

В DNS-панели создайте запись **A** для `squat.example.com`, которая указывает на публичный IPv4 VPS с Dokploy. В зоне `example.com` имя записи обычно `squat`. Проверьте, что DNS уже возвращает адрес VPS, а входящие TCP-порты `80` и `443` доступны Traefik. [Настройка DNS и сертификата](https://docs.dokploy.com/docs/core/domains/others), [проверка домена и Traefik](https://docs.dokploy.com/docs/core/troubleshooting/domains)

## 2. Создайте Application

В проекте Dokploy создайте **Application** с именем, например, `rehab26-live`. Оставьте одну реплику. Данные текущей сессии хранятся в памяти процесса, поэтому все запросы сессии должны попадать в один контейнер.

В обычном разделе **Environment** приложения сохраните эту строку. Укажите адрес, который будет открыт в браузере, со схемой `https://` и без пути.

```dotenv
REHAB26_PUBLIC_ORIGIN=https://squat.example.com
```

В **Domains → Create Domain** заполните поля.

| Поле | Значение |
|---|---|
| Host | `squat.example.com` |
| Path | `/` |
| Internal Path | Пусто, если поле отображается |
| Strip Path | Выключен |
| Container Port | `8000` |
| HTTPS | Включён |
| Certificate | **Let's Encrypt** |

Traefik принимает HTTPS и передаёт запросы контейнеру по HTTP на порт `8000`. Для этого достаточно поля **Container Port** в **Domains**. [Переменные окружения приложения](https://docs.dokploy.com/docs/core/applications#environment), [поля домена и маршрутизация](https://docs.dokploy.com/docs/core/domains#add-domain)

## 3. Соберите из GitHub

1. Если репозиторий ещё не подключён, откройте **Git → GitHub** в Dokploy. Нажмите **Create GitHub App**, затем **Install**. При установке выберите доступ к `wwwdmtr/cv_semester1` и подтвердите **Install & Authorize**. [Подключение GitHub](https://docs.dokploy.com/docs/core/github)
2. Откройте **General** приложения. Выберите источник **GitHub**, репозиторий `wwwdmtr/cv_semester1` и ветку с демо, например `main`. Проверьте в GitHub, что в выбранной ветке есть `deploy/dokploy/Dockerfile`.

   | Поле | Значение |
   |---|---|
   | Build Path | `/` |
   | Build Type | **Dockerfile** |
   | Docker File (Dockerfile Path) | `deploy/dokploy/Dockerfile` |
   | Docker Context Path | `.` |
   | Docker Build Stage | Пусто |

   Введите одну точку `.` в поле **Docker Context Path** и сохраните настройки блока **Build Type**. Пустое поле может показывать точку как подсказку. В этом случае Dokploy использует папку Dockerfile, а для сборки приложения нужен корень репозитория. [Параметры Dockerfile в Dokploy](https://docs.dokploy.com/docs/core/applications/build-type#dockerfile)
3. Сохраните настройки и нажмите **Deploy**. Откройте **Deployments** и дождитесь завершения сборки. Образ содержит веб-интерфейс, сервер и классификатор. Docker загружает MediaPipe Full и браузерные файлы Tasks Vision 0.10.21 во время сборки и проверяет SHA-256.

## Сборка из ZIP через Drop

Из корня исходного репозитория можно подготовить ZIP.

```bash
python3 scripts/export_rehab26_live_docker.py
```

Выполните шаги 1–2, затем выберите **Build Type → Dockerfile** и задайте **Docker File** `Dockerfile`, **Docker Context Path** `.` и корневой **Build Path** `/`, если поле отображается. Сохраните настройки и выберите **Drop** в **General → Provider**. Загрузите `data/processed/rehab26-live-dokploy.zip` как есть. Отправка ZIP запускает сборку. [Загрузка ZIP в Dokploy](https://docs.dokploy.com/docs/core/providers#drag-and-drop-zip-applications)

## Доступ по IP без домена

Для камеры нужен адрес вида `https://203.0.113.10:8443` с сертификатом, которому доверяет телефон и в котором указан IP VPS. Подставьте реальный публичный IPv4. На обычном HTTP по публичному IP браузер блокирует доступ к камере. [Требования браузера](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)

Порт `8000` — это **Target Port** внутри контейнера. `EXPOSE 8000` описывает его, а **Published Port** задаёт номер, доступный по IP снаружи. В примере это `8443`. Если публикуете `8000 → 8000`, укажите `https://203.0.113.10:8000` в браузере и в `REHAB26_PUBLIC_ORIGIN`. Публикация порта передаёт TCP, а HTTPS включается параметрами сертификата ниже. [EXPOSE в Docker](https://docs.docker.com/reference/dockerfile/#expose), [публикация портов в Dokploy](https://docs.dokploy.com/docs/core/applications/advanced#ports)

Создайте **Application** и выберите параметры сборки для GitHub или ZIP. Сохраните настройки прямого HTTPS ниже перед нажатием **Deploy** или загрузкой ZIP.

1. Для теста на своём телефоне выпустите сертификат с временным центром сертификации. Из корня исходного репозитория запустите команду с IP VPS.

   ```bash
   sh scripts/create_rehab26_live_tls.sh 203.0.113.10
   ```

   Передайте `demo-ca.cer` на телефон и установите доверие к этому сертификату. На iPhone это делается после установки профиля в **Настройки → Основные → Об этом устройстве → Доверие сертификатам**. Сертификат действует семь дней. [Инструкция Apple](https://support.apple.com/ru-ru/102390)
2. Передайте `server.pem` и `server.key` на VPS через SSH. В каталоге с этими файлами выполните команды, чтобы разместить их с правами пользователя контейнера.

   ```bash
   sudo install -d -o 65532 -g 65532 -m 0700 /opt/rehab26/tls
   sudo install -o 65532 -g 65532 -m 0600 server.pem server.key /opt/rehab26/tls/
   ```

   В **Advanced → Volumes/Mounts → Bind Mount** укажите **Host Path** `/opt/rehab26/tls` и **Mount Path** `/tls`.
3. В **Advanced → Run Command** укажите **Command** `python`. Добавьте каждый элемент отдельным полем **Arguments** в указанном порядке.

   ```text
   scripts/serve_rehab26_live.py
   --host
   0.0.0.0
   --port
   8000
   --cert
   /tls/server.pem
   --key
   /tls/server.key
   ```

4. В **Environment** задайте `REHAB26_PUBLIC_ORIGIN=https://203.0.113.10:8443`. В **Advanced → Ports** добавьте **Published Port** `8443`, **Target Port** `8000`, протокол **TCP**. Разрешите входящий TCP на порт `8443` на VPS. [Порты и подключения в Dokploy](https://docs.dokploy.com/docs/core/applications/advanced)
5. В **Advanced → Cluster Settings → Swarm Settings → Health Check** задайте проверку TCP, так как на внутреннем порту теперь HTTPS. Сохраните настройки и выполните **Deploy**.

   ```json
   {
     "Test": ["CMD", "python", "-c", "from socket import create_connection; create_connection(('127.0.0.1', 8000), timeout=2).close()"],
     "Interval": 30000000000,
     "Timeout": 3000000000,
     "StartPeriod": 10000000000,
     "Retries": 3
   }
   ```

Для доступа с устройств без установки собственного центра сертификации можно выпустить публично доверенный IP-сертификат Let's Encrypt. Он действует 160 часов. В той же схеме используйте полную цепочку в `server.pem` и ключ в `server.key`. Настройте автоматическое продление и перезапуск сервиса с обновлёнными файлами. [IP-сертификаты Let's Encrypt](https://letsencrypt.org/2026/01/15/6day-and-ip-general-availability), [выпуск через Certbot](https://letsencrypt.org/2026/03/11/shorter-certs-certbot)

## 4. Проверьте приложение

1. Откройте настроенный HTTPS-адрес демо на телефоне. Браузер должен принять сертификат и показать страницу.
2. Нажмите **Включить камеру**, разрешите доступ, встаньте в полный рост со стопами в кадре и дождитесь надписи **Можно начинать**.
3. Сделайте один присед и вернитесь в стойку. Убедитесь, что скелет движется, счётчик увеличился один раз и появилась карточка с результатом.

| Симптом | Что проверить |
|---|---|
| В логе `transferring context: 2B` и несколько ошибок `COPY … not found` | Введите `.` в **Docker Context Path**, сохраните блок **Build Type** и запустите **Deploy** повторно. |
| Сборка не находит Dockerfile | Проверьте ветку, корневой **Build Path** `/` и **Docker File**. Для GitHub укажите `deploy/dokploy/Dockerfile`, для ZIP — `Dockerfile`. |
| По IP отсутствует соединение | Сначала проверьте успешный запуск в **Deployments** и **Logs**. Затем сверьте **Published Port** с портом в URL и проверьте входящие правила VPS для этого порта TCP. |
| `ERR_SSL_PROTOCOL_ERROR` по IP | Проверьте, что процесс использует `--cert` и `--key`. Команда запуска из Dockerfile обслуживает HTTP, а публикация TCP-порта сохраняет протокол. |
| `502 Bad Gateway` | Внутренний порт `8000` в **Domains** и запуск Python в **Logs**. Если приложение просит `--public-origin`, проверьте переменную в **Environment** и снова нажмите **Deploy**. |
| Страница открывается, но включение камеры даёт `403` от API | Сверьте `REHAB26_PUBLIC_ORIGIN` с адресом в строке браузера, включая `https://` и имя хоста. Сохраните значение и перезапустите развёртывание. |
| Сертификат недействителен или браузер блокирует камеру | Проверьте DNS, доступность портов `80` и `443`, настройки HTTPS в **Domains** и разрешение камеры в браузере. |

[Диагностика доменов Dokploy](https://docs.dokploy.com/docs/core/troubleshooting/domains)

## Проверка через Docker

Распакуйте ZIP и выполните команды из папки с файлом Dockerfile.

```bash
docker build -t rehab26-live .
docker run --rm -p 127.0.0.1:8080:8000 \
  -e REHAB26_PUBLIC_ORIGIN=http://127.0.0.1:8080 rehab26-live
```

Для проверки камеры на компьютере откройте `http://127.0.0.1:8080`. Сборка загружает базовый образ из Docker Hub, Python-зависимости из PyPI и MediaPipe из npm и Google Cloud Storage.
