import uuid
from typing import Any

from sqlmodel import Session, select

from app.core.security import get_password_hash, verify_password
# from app.models.models import Item, ItemCreate, User, UserCreate, UserUpdate
from app.models.models import Item, ItemCreate, UserUpdate
from app.db.models import User
from app.schemas import UserCreate # 20250920 新增


# 20250920 注释掉
def create_user(*, session: Session, user_create: UserCreate) -> User:
    db_obj = User.model_validate(
        user_create, update={"hashed_password": get_password_hash(user_create.password)}
    )
    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj

# 20250920 新增
def create_user(*, session: Session, user_create: UserCreate) -> User:

    # 获取User模型允许的字段列表
    allowed_fields = {field.name for field in User.__table__.columns}

    # 创建字典形式的数据，并添加哈希密码
    user_data = user_create.model_dump()
    user_data["hashed_password"] = get_password_hash(user_create.password)

    # 移除密码字段和User模型不存在的字段
    user_data.pop("password", None)
    user_data = {k: v for k, v in user_data.items() if k in allowed_fields}

    # 创建User实例
    db_obj = User(**user_data)

    session.add(db_obj)
    session.commit()
    session.refresh(db_obj)
    return db_obj

def update_user(*, session: Session, db_user: User, user_in: UserUpdate) -> Any:
    user_data = user_in.model_dump(exclude_unset=True)
    extra_data = {}
    if "password" in user_data:
        password = user_data["password"]
        hashed_password = get_password_hash(password)
        extra_data["hashed_password"] = hashed_password
    db_user.sqlmodel_update(user_data, update=extra_data)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


def get_user_by_email(*, session: Session, email: str) -> User | None:
    statement = select(User).where(User.email == email)
    session_user = session.exec(statement).first()
    return session_user


def authenticate(*, session: Session, email: str, password: str) -> User | None:
    db_user = get_user_by_email(session=session, email=email)
    if not db_user:
        return None
    if not verify_password(password, db_user.hashed_password):
        return None
    return db_user


def create_item(*, session: Session, item_in: ItemCreate, owner_id: uuid.UUID) -> Item:
    db_item = Item.model_validate(item_in, update={"owner_id": owner_id})
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item
