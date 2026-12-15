import pytest

from models.user_model import RegisterUserResponse


class TestUser:

    @pytest.mark.api
    def test_create_user(self, super_admin, creation_user_data):
        response = super_admin.api.user_api.create_user(creation_user_data)
        response_data = RegisterUserResponse(**response.json())

        assert response_data.id and response_data.id != '', "ID должен быть не пустым"
        assert response_data.email == creation_user_data.email
        assert response_data.fullName == creation_user_data.fullName
        assert response_data.roles == creation_user_data.roles
        assert response_data.verified is True

    @pytest.mark.api
    def test_get_user_by_locator(self, super_admin, creation_user_data):
        created_user_response = super_admin.api.user_api.create_user(creation_user_data)
        response_data = RegisterUserResponse(**created_user_response.json())
        response_by_id = RegisterUserResponse(**super_admin.api.user_api.get_user(response_data.id).json())
        response_by_email = RegisterUserResponse(**super_admin.api.user_api.get_user(creation_user_data.email).json())

        assert response_by_id == response_by_email, "Содержание ответов должно быть идентичным"
        assert response_by_id.id and response_by_id.id != '', "ID должен быть не пустым"
        assert response_by_id.email == creation_user_data.email
        assert response_by_id.fullName == creation_user_data.fullName
        assert response_by_id.verified is True

    @pytest.mark.api
    def test_get_user_by_id_common_user(self, common_user):
        common_user.api.user_api.get_user(common_user.email, expected_status=403)

