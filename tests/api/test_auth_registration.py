import requests
from conftest import unauthenticated_api_manager
from custom_requester.custom_requester import CustomRequester
import pytest
from clients.api_manager import ApiManager
from models.user_model import RegisterUserResponse


class TestAuth:

    @pytest.mark.api
    def test_register_user(self, api_manager: ApiManager, creation_user_data):
        response = api_manager.auth_api.register_user(user_data=creation_user_data)
        register_user_response = RegisterUserResponse(**response.json())
        assert register_user_response.email == creation_user_data.email, "Email не совпадает"

    @pytest.mark.api
    def test_register_and_login_user(self, common_user):
        login_data = {
            "email": common_user.email,
            "password": common_user.password,
        }
        response = common_user.api.auth_api.login_user(login_data)
        response_data = response.json()

        assert "accessToken" in response_data
        assert response_data["user"]["email"] == common_user.email

    @pytest.mark.api
    def test_get_user_info(self, super_admin, registered_user):
        response = super_admin.api.user_api.get_user_info(registered_user.id)
        response_data = RegisterUserResponse(**response.json())

        assert response_data.email == registered_user.email
        assert response_data.id == registered_user.id

    @pytest.mark.api
    def test_delete_user(self, super_admin, registered_user):
        id = registered_user.id
        response = super_admin.api.user_api.delete_user(id)

    @pytest.mark.api
    def test_logout_user(self, common_user):
        common_user.api.auth_api.logout()

        assert 'authorization' not in common_user.api.session.headers







