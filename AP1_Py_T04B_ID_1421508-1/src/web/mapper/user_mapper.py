"""Преобразование пользовательских моделей между web и domain."""

from domain.model.sign_up_request import SignUpRequest
from domain.model.user import User
from web.model.sign_up_request_dto import SignUpRequestDto
from web.model.user_dto import UserDto


class WebUserMapper:
    @staticmethod
    def sign_up_to_domain(dto: SignUpRequestDto) -> SignUpRequest:
        if not isinstance(dto.login, str) or not isinstance(dto.password, str):
            raise ValueError("Логин и пароль должны быть строками")
        return SignUpRequest(login=dto.login, password=dto.password)

    @staticmethod
    def to_dto(user: User) -> UserDto:
        return UserDto(user_id=str(user.user_id), login=user.login)

    @staticmethod
    def to_dict(dto: UserDto) -> dict[str, str]:
        return {"id": dto.user_id, "login": dto.login}
