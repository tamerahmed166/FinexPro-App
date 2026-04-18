# إعداد PostgreSQL للإنتاج

## المتغيرات (`.env` في `backend/`)

| المتغير | الوصف |
|---------|--------|
| `ENVIRONMENT` | `production` لتفعيل التحقق الصارم |
| `REGISTRY_DATABASE_URL` | `postgresql+psycopg2://USER:PASS@HOST:5432/REGISTRY_DB` — مستخدمون، شركات، refresh tokens |
| `PLATFORM_DATABASE_URL` | نفس النمط — أدوار وصلاحيات المنصة |
| `TENANT_DATABASE_URL` | قاعدة **واحدة**؛ كل شركة في **schema** اسمها `tenant_<company_id>` |
| `DATABASE_URL` | (اختياري) قاعدة قديمة `finexpro` لمزامنة أولية من جداول `roles`/`companies`؛ إن لم تُضبط يُستخدم `REGISTRY_DATABASE_URL` للمحاولة |

التطوير المحلي بدون PostgreSQL: اترك `REGISTRY_DATABASE_URL` و`PLATFORM_DATABASE_URL` و`TENANT_DATABASE_URL` فارغة ليُستخدم SQLite كما سبق (`registry.db`، `platform.db`، `data/companies/company_*.db`).

## إنشاء قواعد البيانات

```sql
CREATE DATABASE finexpro_registry;
CREATE DATABASE finexpro_platform;
CREATE DATABASE finexpro_tenants;
```

امنح المستخدم نفس الصلاحيات على الثلاثة أو استخدم مستخدمين منفصلين حسب سياسة الأمان.

## التشغيل الأول

1. ضبط المتغيرات ثم تشغيل الخادم: الجداول تُنشأ تلقائياً (`create_all` / DDL).
2. (اختياري) ترقية Alembic بعد أول تشغيل ناجح:
   ```bash
   cd backend
   set ALEMBIC_DATABASE_URL=postgresql+psycopg2://.../finexpro_registry
   python -m alembic upgrade head
   ```
   أو `alembic stamp head` إذا كان الهيكل مُنشأاً بالفعل من التطبيق.

## المستأجرون (Tenant)

على PostgreSQL، بيانات كل شركة معزولة في `schema` باسم `tenant_<id>` داخل `TENANT_DATABASE_URL`. حقل `companies.db_file_path` يُخزّن وسيطاً مثل `pg:tenant_14`.

جدول `companies` وهمي داخل كل schema لدعم مفاتيح أجنبية موجودة في النماذج (`company_id`).

## المزامنة من `DATABASE_URL`

إن وُجدت قاعدة `finexpro` القديمة (SQLite أو PostgreSQL) بجداول `companies`/`users` و`roles`، تُقرأ عند `init_db` وتُنسخ إلى السجل والمنصة. إن لم توجد الجداول، تُطبع رسالة تحذير ويُكمل التشغيل.

## التبعيات

- `psycopg2-binary`
- `alembic` (ترحيلات لاحقة)

## النسخ الاحتياطي

انسخ كل قاعدة PostgreSQL (`pg_dump`) بشكل منفصل؛ لقاعدة المستأجرين يكفي `pg_dump` لقاعدة `finexpro_tenants` (تشمل كل الـ schemas).
