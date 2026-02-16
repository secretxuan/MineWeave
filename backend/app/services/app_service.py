from typing import Optional, List
from sqlalchemy.orm import Session
from ..models import App, AppCreate
from ..models.models import generate_uuid
import secrets


class AppService:
    def __init__(self, db: Session):
        self.db = db

    def _generate_api_key(self) -> str:
        return f"sk-{secrets.token_urlsafe(32)}"

    def create_app(self, app_data: AppCreate, user_id: str) -> App:
        app = App(
            name=app_data.name,
            description=app_data.description,
            workflow_id=app_data.workflow_id,
            app_type=app_data.app_type,
            owner_id=user_id,
            api_key=self._generate_api_key()
        )
        self.db.add(app)
        self.db.commit()
        self.db.refresh(app)
        return app

    def get_app(self, app_id: str) -> Optional[App]:
        return self.db.query(App).filter(App.id == app_id).first()

    def get_app_by_api_key(self, api_key: str) -> Optional[App]:
        return self.db.query(App).filter(App.api_key == api_key).first()

    def get_user_apps(self, user_id: str) -> List[App]:
        return self.db.query(App).filter(App.owner_id == user_id).all()

    def update_app(self, app_id: str, **kwargs) -> Optional[App]:
        app = self.get_app(app_id)
        if not app:
            return None

        for key, value in kwargs.items():
            setattr(app, key, value)

        self.db.commit()
        self.db.refresh(app)
        return app

    def delete_app(self, app_id: str) -> bool:
        app = self.get_app(app_id)
        if not app:
            return False

        self.db.delete(app)
        self.db.commit()
        return True

    def regenerate_api_key(self, app_id: str) -> Optional[str]:
        app = self.get_app(app_id)
        if not app:
            return None

        app.api_key = self._generate_api_key()
        self.db.commit()
        return app.api_key
