import requests
import pytest
from clients.api_manager import ApiManager
import os
from dotenv import load_dotenv
from utils.data_generator import DataGenerator
from resources.user_creds import SuperAdminCreds
from entities.user import User
from constants.roles import Roles
from models.user_model import TestUser, RegisterUserResponse
from sqlalchemy.orm import Session
from db_requester.db_client import get_db_session
from db_requester.db_helpers import DBHelper
from models.movie_model import Movie

load_dotenv()

@pytest.fixture(scope="session")
def session():
    http_session = requests.Session()
    yield http_session
    http_session.close()


@pytest.fixture(scope="session")
def api_manager(session):
    return ApiManager(session)



@pytest.fixture(scope="session")
def admin_api_manager():
    session = requests.Session()
    manager = ApiManager(session)
    manager.auth_api.authenticate((os.getenv("ADMIN_EMAIL"), os.getenv("ADMIN_PASSWORD")))

    yield manager
    session.close()


@pytest.fixture
def test_user() -> TestUser:
    password = DataGenerator.generate_random_password()

    return TestUser(
        email = DataGenerator.generate_random_email(),
        fullName = DataGenerator.generate_random_name(),
        password = password,
        passwordRepeat = password,
        roles = [Roles.USER]
    )


@pytest.fixture(scope="function")
def registered_user(api_manager, creation_user_data) -> RegisterUserResponse:
    response = api_manager.auth_api.register_user(creation_user_data).json()
    user = RegisterUserResponse(**response)
    return user


@pytest.fixture(scope="session")
def unauthenticated_api_manager():
    session = requests.Session()
    yield ApiManager(session)
    session.close()


@pytest.fixture(scope="function")
def test_movie_info(genre_ids):

    return {
        'name': DataGenerator.generate_random_movie_name(),
        'imageUrl': DataGenerator.generate_random_img_url(),
        "price": DataGenerator.generate_random_price(),
        'description': DataGenerator.generate_random_description(),
        'location': DataGenerator.generate_random_location(),
        'published': True,
        'genreId': DataGenerator.generate_random_genre_id(genre_ids)

    }


@pytest.fixture(scope="function")
def created_movie(super_admin, test_movie_info):

    response = super_admin.api.movies_api.create_movie(test_movie_info)
    created_movie_info = Movie(**response.json())

    yield created_movie_info

    movie_id = created_movie_info.id

    super_admin.api.movies_api.delete_movie_if_exists(movie_id)



@pytest.fixture(scope="function")
def deleted_movie(super_admin, created_movie):
    movie_id = created_movie.id
    movie_data = created_movie
    super_admin.api.movies_api.delete_movie(movie_id)

    return movie_data


@pytest.fixture(scope="function")
def test_part_movie_info():
    return {
        'name': DataGenerator.generate_random_movie_name(),
        'imageUrl': DataGenerator.generate_random_img_url(),
        "price": DataGenerator.generate_random_price(),
        'description': DataGenerator.generate_random_description()


    }

@pytest.fixture(scope="function")
def test_wrong_movie_info():
    return {
        'name': DataGenerator.generate_random_negative_number(),
        "imageUrl": DataGenerator.generate_random_name(),
        "price": DataGenerator.generate_random_city(),
        'description': DataGenerator.generate_random_price(),
        'location': DataGenerator.generate_random_city(),
        'published': DataGenerator.generate_random_negative_number(),
        'genreId': DataGenerator.generate_random_description()
    }



@pytest.fixture(scope="function")
def test_wrong_part_movie_info():
    return {
        'name': DataGenerator.generate_random_negative_number(),
        "imageUrl": DataGenerator.generate_random_name(),
        "price": DataGenerator.generate_random_city(),
        'description': DataGenerator.generate_random_price(),
    }


@pytest.fixture(scope="function")
def test_filters(created_movie):
    return {
        'minPrice': created_movie.price - 1,
        'maxPrice': created_movie.price + 1,
        'locations': created_movie.location,
    }

@pytest.fixture(scope="function")
def genre_ids(api_manager):
    response = api_manager.genres_api.get_genres()
    genres_data = response.json()

    genre_ids = [genre['id'] for genre in genres_data]

    if not genre_ids:
        pytest.fail('Фикстура genre_ids вернула пустой список жанров')

    return genre_ids

@pytest.fixture
def user_session():
    user_pool = []

    def _create_user_session():
        session = requests.Session()
        user_session = ApiManager(session)
        user_pool.append(user_session)
        return user_session

    yield _create_user_session

    for user in user_pool:
        user.close_session()


@pytest.fixture
def super_admin(user_session):
    new_session = user_session()

    super_admin = User(
        SuperAdminCreds.USERNAME,
        SuperAdminCreds.PASSWORD,
        [Roles.SUPER_ADMIN.value],
        new_session)

    super_admin.api.auth_api.authenticate(super_admin.creds, expected_status=201)
    return super_admin


@pytest.fixture(scope="function")
def creation_user_data(test_user) -> TestUser:
    return test_user.model_copy(update={
        "verified": True,
        "banned": False
    }, deep=True)

@pytest.fixture
def common_user(user_session, super_admin, creation_user_data):
    new_session = user_session()

    common_user = User(
        creation_user_data.email,
        creation_user_data.password,
        [Roles.USER.value],
        new_session)

    super_admin.api.user_api.create_user(creation_user_data)
    common_user.api.auth_api.authenticate(common_user.creds)
    return common_user

@pytest.fixture
def admin_user(user_session, super_admin, creation_user_data):
    new_session = user_session()

    admin_user = User(
        creation_user_data.email,
        creation_user_data.password,
        [Roles.ADMIN.value],
        new_session
    )

    super_admin.api.user_api.create_user(creation_user_data)
    admin_user.api.auth_api.authenticate(admin_user.creds)
    return admin_user

@pytest.fixture(scope="module")
def db_session() -> Session:
    db_session = get_db_session()
    yield db_session
    db_session.close()

@pytest.fixture(scope="function")
def db_helper(db_session) -> DBHelper:

    db_helper = DBHelper(db_session)
    return db_helper

@pytest.fixture(scope="function")
def created_test_user(db_helper):

    user = db_helper.create_test_user(DataGenerator.generate_user_data())
    yield user
    # Cleanup после теста
    if db_helper.get_user_by_id(user.id):
        db_helper.delete_user(user)