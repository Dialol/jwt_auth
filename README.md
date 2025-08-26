## Задача

Необходимо реализовать backend-приложение – собственную систему
аутентификации и авторизации. Приложение не должно быть
полностью
основано
на
фреймворков, идущих «из коробки».
Основной задачей разработки является продумывание и предложение
собственной системы доступа к ресурсам (Вы должны продумать схему
БД, описать ее составляющие , которые будут отражать правила, к каким
ресурсам и какие действия может совершать определенный пользователь).
Приложение должно реализовывать следующий функционал:
Основные модули системы
1 Взаимодействие с пользователем
Позволяет пользователям регистрироваться, входить в систему, выходить из
учетной записи, обновлять свои данные и удалять аккаунт.
 Регистрация: Ввод имени (фамилии, отчества), email, пароля, повтор
пароля.
 Обновление информации: Пользователь может редактировать свой
профиль.
 Удаление пользователя: Удаление аккаунта (мягкое) — пользователь
инициирует удаление, происходит logout, пользователь больше не может
залогиниться, но при этом в базе учетная запись остается со статусом
is_active=False.
 Login: пользователь входить в систему по email и паролю.
 Logout: пользователь выходит из системы.
* После login система при последующих обращениях должна
идентифицировать пользователя.
2 Система разграничения прав доступа.
 Вы должны продумать и в текстовом файле или в REAME.md описать
схему вашей структуры управления ограничениями доступа.
 Реализованы соответствующие таблицы в БД.
 Таблицы заполнены тестовыми данными для минимальной отработки
приложения для демонстрации работающей системы.
 Если пользователь имеет доступ к ресурсу по вышеописанным
правилам, ему выдается запрашиваемый ресурс. Если по входящему
запросу не удается определить залогиненного пользователя, выдается
ошибка 401 Если пользователь определен, но запрашиваемый ресурс
ему не доступен 403 ошибка — Forbidden.
 Реализовать API с возможностью получения и изменения этих правил
пользователю, имеющему роль администратора.
3 Минимальные вымышленные объекты бизнес-приложения, к которым
могла бы применяться созданная система.
Таблицы в БД создавать не требуется. Можно просто написать Mock-View,
которые по обращениям будут выдавать список потенциальных объектов или
описанные выше ошибки.
Выбор технологий на Ваше усмотрение. Наш совет — DRF + Postgres.
P.S. Даже если не удастся полностью выполнить задание, у
обучающегося появится понимание различий между аутентификацией и
авторизацией, знания о формировании jwt-токенов, что такое сессии, как
они связаны с вопросами и ответами клиента и сервера, как работает
login и logout в системах, как можно управлять безопасностью любого
приложения.

## Решение
Задачу выполнил с помощью FastAPI + PostgreSQL
Система разграничения прав - аналог RBAC (права доступа группируются по ролям, 
а пользователи получают доступ к ресурсам уже в зависимости от своей роли) на примере
3 ролей: admin, manager, user.
Реализовал проверку ролей просто через if, вообще созданны отдельно таблицы 
и планировал к ним прикрутить проверку роли, blacklist, тесты, так же добавить подробные
докстринги, но тогда тестовое занимает слишком много времени. 
Можно усложнять и усложнять, в итоге использовать keycloack. 

# Запуск

```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
docker-compose up -d

# создать файл с переменными
.env
DATABASE_URL=postgresql://postgres:password@localhost:5432/auth_system
SECRET_KEY=my-super-secret-key-for-jwt-tokens
ACCESS_TOKEN_EXPIRE_MINUTES=30

uvicorn app.main:app --reload
curl http://localhost:8000/
```

## Тесты

Получаем и проверяем токены
```Bash
ADMIN_TOKEN=$(curl -s -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "admin@example.com", "password": "admin123"}' | jq -r .access_token)

MANAGER_TOKEN=$(curl -s -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "manager@example.com", "password": "manager123"}' | jq -r .access_token)

USER_TOKEN=$(curl -s -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "user123"}' | jq -r .access_token)

echo "Admin: $ADMIN_TOKEN"
echo "Manager: $MANAGER_TOKEN"  
echo "User: $USER_TOKEN"
```

Тестируем админа
```Bash
curl -X GET http://localhost:8000/admin -H "Authorization: Bearer $ADMIN_TOKEN"
echo
curl -X GET http://localhost:8000/data -H "Authorization: Bearer $ADMIN_TOKEN"
echo
curl -X GET http://localhost:8000/users -H "Authorization: Bearer $ADMIN_TOKEN"
echo
curl -X GET http://localhost:8000/posts -H "Authorization: Bearer $ADMIN_TOKEN"
echo
curl -X POST http://localhost:8000/posts -H "Authorization: Bearer $ADMIN_TOKEN" -H "Content-Type: application/json" -d '{"title": "Admin post"}'
echo
```

Менеджера
```Bash
url -X GET http://localhost:8000/data -H "Authorization: Bearer $MANAGER_TOKEN"
echo
curl -X GET http://localhost:8000/users -H "Authorization: Bearer $MANAGER_TOKEN"
echo
curl -X GET http://localhost:8000/posts -H "Authorization: Bearer $MANAGER_TOKEN"
echo
curl -X POST http://localhost:8000/posts -H "Authorization: Bearer $MANAGER_TOKEN" -H "Content-Type: application/json" -d '{"title": "Manager post"}'
echo
curl -X GET http://localhost:8000/admin -H "Authorization: Bearer $MANAGER_TOKEN"
echo
```

User
curl -X GET http://localhost:8000/data -H "Authorization: Bearer $USER_TOKEN"
echo
curl -X GET http://localhost:8000/posts -H "Authorization: Bearer $USER_TOKEN"
echo
curl -X POST http://localhost:8000/posts -H "Authorization: Bearer $USER_TOKEN" -H "Content-Type: application/json" -d '{"title": "User post"}'
echo
curl -X GET http://localhost:8000/users -H "Authorization: Bearer $USER_TOKEN"
echo
curl -X GET http://localhost:8000/admin -H "Authorization: Bearer $USER_TOKEN"
echo
