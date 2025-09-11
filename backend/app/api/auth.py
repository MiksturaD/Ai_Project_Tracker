from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from datetime import timedelta
from sqlalchemy.orm import Session

from .. import schemas, config, database, models
from ..auth import authenticate_user, create_access_token, get_password_hash
from ..database import get_db

router = APIRouter()

# Эндпоинт для логина администратора и получения JWT токена
@router.post("/token", response_model=schemas.Token, summary="Get JWT token for admin")
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """
    Аутентификация администратора.
    При успешной аутентификации возвращает JWT Access Token.
    """
    # Проверяем учетные данные пользователя
    user = authenticate_user(db, config.settings.ADMIN_EMAIL, form_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    # Создаем access token, если аутентификация успешна
    access_token_expires = timedelta(minutes=config.settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email, "is_admin": user.is_admin}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

# Эндпоинт для создания начального администратора (можно удалить после первого запуска)
# Это вспомогательный эндпоинт для инициализации, в реальном приложении админ может быть создан через миграцию
@router.post("/register_admin", response_model=schemas.User, summary="Register initial admin user (development only)")
async def register_admin(db: Session = Depends(get_db)):
    """
    Регистрация начального администратора.
    Используется для первоначальной настройки. В реальном приложении админ создается иначе.
    """
    # Проверяем, существует ли уже администратор
    admin_user = db.query(models.User).filter(models.User.email == config.settings.ADMIN_EMAIL).first()
    if admin_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Admin user already registered")

    # Хешируем пароль администратора
    hashed_password = get_password_hash(config.settings.ADMIN_PASSWORD)

    # Создаем нового пользователя-администратора
    new_admin = models.User(
        name="Admin",
        email=config.settings.ADMIN_EMAIL,
        is_admin=True,
        # В этом месте мы не храним пароль, так как authenticate_user сравнивает его с config.settings.ADMIN_PASSWORD
        # Для хранения пароля в БД, нужно было бы добавить поле для хеша пароля в модель User
        # В данном MVP используется упрощенная схема, где пароль админа сравнивается с переменной окружения
        telegram_id=0 # У администратора нет Telegram ID в этой схеме
    )
    db.add(new_admin)
    db.commit()
    db.refresh(new_admin)
    return new_admin
