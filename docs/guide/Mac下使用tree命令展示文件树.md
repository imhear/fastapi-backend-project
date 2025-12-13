在 Mac 上，可以使用 Homebrew 来安装：
brew install tree

执行 tree 命令时排除特定的目录（如 docs 和 __pycache__ 和 alembic）# 用cmd+r替换‘NBSPNBSP’为4个普通空格；
((.venv) ) wutaodeMacBook-Pro:backend wutao$ tree -I 'docs|olddocs20251014|__pycache__|alembic|db.py|Dockerfile|Makefile|README.md|alembic.ini|dependencies|crud.py|initial_data.py|permission_docs.md|session.py|scripts'
.
├── app
│    ├── __init__.py
│    ├── api
│    │    ├── __init__.py
│    │    ├── deps.py
│    │    ├── main.py
│    │    ├── static
│    │    │    └── swagger-ui
│    │    │        ├── favicon.png
│    │    │        ├── swagger-ui-bundle.js
│    │    │        └── swagger-ui.css
│    │    └── v1
│    │        ├── __init__
│    │        └── endpoints
│    │            ├── __init__
│    │            ├── login.py
│    │            ├── roles.py
│    │            └── users.py
│    ├── backend_pre_start.py
│    ├── core
│    │    ├── __init__.py
│    │    ├── config.py
│    │    ├── events.py
│    │    ├── exceptions.py
│    │    ├── responses.py
│    │    └── security.py
│    ├── db
│    │    ├── __init__.py
│    │    ├── base.py
│    │    ├── models
│    │    │    ├── __init__.py
│    │    │    ├── permission.py
│    │    │    ├── role.py
│    │    │    └── user.py
│    │    └── repositories
│    │        ├── __init__.py
│    │        ├── permission_repository.py
│    │        ├── role_repository.py
│    │        └── user_repository.py
│    ├── di
│    │    └── container.py
│    ├── email-templates
│    │    ├── build
│    │    │    ├── new_account.html
│    │    │    ├── reset_password.html
│    │    │    └── test_email.html
│    │    └── src
│    │        ├── new_account.mjml
│    │        ├── reset_password.mjml
│    │        └── test_email.mjml
│    ├── enums
│    │    ├── __init__.py
│    │    └── permissions.py
│    ├── main.py
│    ├── schemas
│    │    ├── __init__.py
│    │    ├── base.py
│    │    ├── permission.py
│    │    ├── relationship.py
│    │    ├── role.py
│    │    └── user.py
│    ├── services
│    │    ├── __init__.py
│    │    ├── auth_service.py
│    │    ├── permission_service.py
│    │    ├── role_service.py
│    │    └── user_service.py
│    ├── tests
│    │    ├── __init__.py
│    │    ├── api
│    │    │    ├── __init__.py
│    │    │    └── routes
│    │    │        ├── __init__.py
│    │    │        ├── test_items.py
│    │    │        ├── test_login.py
│    │    │        ├── test_private.py
│    │    │        └── test_users.py
│    │    ├── conftest.py
│    │    ├── crud
│    │    │    ├── __init__.py
│    │    │    └── test_user.py
│    │    └── utils
│    │        ├── __init__.py
│    │        ├── item.py
│    │        ├── user.py
│    │        └── utils.py
│    ├── tests_pre_start.py
│    └── utils
│        ├── __init__.py
│        ├── permission_checker.py
│        ├── permission_decorators.py
│        └── utils.py
├── poetry.lock
├── pyproject.toml
└── uv.lock

24 directories, 72 files
((.venv) ) wutaodeMacBook-Pro:backend wutao$ 


((.venv) ) wutaodeMacBook-Pro:backend wutao$ tree -I 'docs|__pycache__|alembic'
├── Dockerfile
├── Makefile
├── README.md
├── alembic.ini
├── app
│       ├── __init__.py
│       ├── api
│       │       ├── __init__.py
│       │       ├── deps.py
│       │       ├── main.py
│       │       ├── static
│       │       │       └── swagger-ui
│       │       │           ├── favicon.png
│       │       │           ├── swagger-ui-bundle.js
│       │       │           └── swagger-ui.css
│       │       └── v1
│       │           ├── __init__
│       │           └── endpoints
│       │               ├── __init__
│       │               ├── knowledge_nodes.py
│       │               ├── login.py
│       │               ├── node_practices.py
│       │               ├── roles.py
│       │               └── users.py
│       ├── backend_pre_start.py
│       ├── core
│       │       ├── __init__.py
│       │       ├── config.py
│       │       ├── db.py
│       │       ├── events.py
│       │       ├── exceptions.py
│       │       ├── responses.py
│       │       └── security.py
│       ├── crud.py
│       ├── db
│       │       ├── __init__.py
│       │       ├── base.py
│       │       ├── models
│       │       │       ├── __init__.py
│       │       │       ├── knowledge_node.py
│       │       │       ├── knowledge_relation.py
│       │       │       ├── node_practice.py
│       │       │       ├── permission.py
│       │       │       ├── role.py
│       │       │       └── user.py
│       │       ├── repositories
│       │       │       ├── __init__.py
│       │       │       ├── knowledge_node_repository.py
│       │       │       ├── node_practice_repository.py
│       │       │       ├── permission_repository.py
│       │       │       ├── role_repository.py
│       │       │       └── user_repository.py
│       │       └── session.py
│       ├── dependencies
│       │       └── dependencies.py
│       ├── di
│       │       └── container.py
│       ├── email-templates
│       │       ├── build
│       │       │       ├── new_account.html
│       │       │       ├── reset_password.html
│       │       │       └── test_email.html
│       │       └── src
│       │           ├── new_account.mjml
│       │           ├── reset_password.mjml
│       │           └── test_email.mjml
│       ├── enums
│       │       ├── __init__.py
│       │       └── permissions.py
│       ├── initial_data.py
│       ├── main.py
│       ├── schemas
│       │       ├── __init__.py
│       │       ├── base.py
│       │       ├── knowledge_node.py
│       │       ├── node_practice.py
│       │       ├── permission.py
│       │       ├── relationship.py
│       │       ├── role.py
│       │       └── user.py
│       ├── scripts
│       │       ├── __init__.py
│       │       ├── reset_superuser_password.py
│       │       └── sync_permissions_to_db.py
│       ├── services
│       │       ├── __init__.py
│       │       ├── auth_service.py
│       │       ├── knowledge_service.py
│       │       ├── node_practice_service.py
│       │       ├── permission_service.py
│       │       ├── role_service.py
│       │       └── user_service.py
│       ├── tests
│       │       ├── __init__.py
│       │       ├── api
│       │       │       ├── __init__.py
│       │       │       └── routes
│       │       │           ├── __init__.py
│       │       │           ├── test_items.py
│       │       │           ├── test_login.py
│       │       │           ├── test_private.py
│       │       │           └── test_users.py
│       │       ├── conftest.py
│       │       ├── crud
│       │       │       ├── __init__.py
│       │       │       ├── test_knowledge_practice_services.py
│       │       │       └── test_user.py
│       │       ├── scripts
│       │       │       ├── __init__.py
│       │       │       ├── test_backend_pre_start.py
│       │       │       └── test_test_pre_start.py
│       │       └── utils
│       │           ├── __init__.py
│       │           ├── item.py
│       │           ├── user.py
│       │           └── utils.py
│       ├── tests_pre_start.py
│       └── utils
│           ├── __init__.py
│           ├── permission_checker.py
│           ├── permission_decorators.py
│           ├── permission_docs.md
│           └── utils.py
├── poetry.lock
├── pyproject.toml
├── scripts
│       ├── db
│       ├── format.sh
│       ├── lint.sh
│       ├── prestart.sh
│       ├── test.sh
│       ├── tests-start.sh
│       └── tools
└── uv.lock

30 directories, 105 files
((.venv) ) wutaodeMacBook-Pro:backend wutao$