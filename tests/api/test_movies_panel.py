import allure
import pytest
from db_models.movies import MovieDBModel
from models.movie_model import Movie, MoviesResponse
from conftest import super_admin, common_user, admin_user
from utils.data_generator import DataGenerator


@allure.epic('Тестирование api Movies')
@allure.feature('Movies')
@pytest.mark.smoke
class TestMoviesApi:

    @allure.title('Получение списка всех фильмов')
    @allure.story('Права доступа')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_get_movies(self, unauthenticated_api_manager):
        with allure.step('Запросить список фильмов без авторизации'):
            response = unauthenticated_api_manager.movies_api.get_movies()
            response_data = MoviesResponse(**response.json())

        with allure.step('Проверить содержимое и пагинацию ответа'):
            assert len(response_data.movies) > 0
            assert  response_data.count > 0
            assert response_data.page == 1
            assert response_data.pageSize == 10

        with allure.step('Очистить заголовки после выполнения теста'):
            unauthenticated_api_manager.movies_api.reset_headers()

    @allure.title('Фильтрация списка фильмов')
    @allure.story('Фильтрация')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.smoke
    def test_get_filtered_movies(self, unauthenticated_api_manager, test_filters):
        with allure.step('Запросить фильмы с заданными фильтрами'):
            response = unauthenticated_api_manager.movies_api.get_movies(params=test_filters)
            response_data = MoviesResponse(**response.json())

        with allure.step('Проверить, что каждый фильм соответствует фильтрам'):
            for movie_poster in response_data.movies:
                assert movie_poster.price >= test_filters['minPrice']
                assert movie_poster.price <= test_filters['maxPrice']
                assert movie_poster.location == test_filters['locations']

        with allure.step('Очистить заголовки после выполнения теста'):
            unauthenticated_api_manager.movies_api.reset_headers()


    @allure.title('Создание фильма')
    @allure.story('Создания фильма')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    def test_create_movie(self, super_admin, test_movie_info):
        with allure.step('Отправить запрос на создание фильма'):
            response = super_admin.api.movies_api.create_movie(test_movie_info)
            response_data = Movie(**response.json())

        with allure.step('Проверить, что данные созданного фильма совпадают с переданными'):
            assert test_movie_info['name'] == response_data.name
            assert test_movie_info['price'] == response_data.price
            assert test_movie_info['description'] == response_data.description
            assert test_movie_info['location'] == response_data.location
            assert test_movie_info['genreId'] == response_data.genreId
            assert test_movie_info['published'] == response_data.published

    @allure.title('Получение информации о фильме по ID')
    @allure.story('Права доступа')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.slow
    @pytest.mark.smoke
    def test_get_movie(self, common_user, created_movie):
        movie_id = created_movie.id

        with allure.step(f'Запросить фильм с ID {movie_id}'):
            response = common_user.api.movies_api.get_movie_info(movie_id)
            response_data = Movie(**response.json())

        with allure.step('Проверить ID и название фильма'):
            assert response_data.id == movie_id
            assert response_data.name == created_movie.name


    @allure.title('Удаление фильма')
    @allure.story('Права доступа')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.smoke
    @pytest.mark.db
    def test_delete_movie(self, super_admin, created_movie, db_helper,test_movie_info):
        movie_id = created_movie.id

        with allure.step(f'Удалить фильм с ID {movie_id}'):
            response = super_admin.api.movies_api.delete_movie(movie_id)
            response_data = Movie(**response.json())

        with allure.step('Проверить, что в ответе вернулся ID удалённого фильма'):
            assert response_data.id == movie_id

        with allure.step('Проверить, что запрос фильма возвращает 404'):
            super_admin.api.movies_api.get_movie_info(movie_id, expected_status=404)

        with allure.step('Проверить что удаленный фильм отсутсвует в базе данных'):
            assert db_helper.get_movie_by_id(movie_id) is None

    @allure.title('Частичное обновление фильма')
    @allure.story('Корректность частичного обновления фильма')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.api
    def test_update_movie(self, super_admin, created_movie, test_part_movie_info):
        movie_id = created_movie.id
        old_movie_data = created_movie

        with allure.step(f'Отправка частичного обновление фильма с ID {movie_id}'):
            response = super_admin.api.movies_api.update_movie(movie_id, test_part_movie_info)
            updated_movie_info = Movie(**response.json())

        with allure.step('Проверка обновлённых полей'):
            assert updated_movie_info.name == test_part_movie_info['name']
            assert updated_movie_info.imageUrl == test_part_movie_info['imageUrl']
            assert updated_movie_info.price == test_part_movie_info['price']
            assert (updated_movie_info.description== test_part_movie_info['description'])

        with allure.step('Проверка, что необновлённые поля не изменились'):
            assert updated_movie_info.genreId == old_movie_data.genreId
            assert updated_movie_info.published == old_movie_data.published
            assert updated_movie_info.location == old_movie_data.location

    @allure.title('Запрос списка фильмов с некорректными фильтрами')
    @allure.story('Проверка валидации параметров списка фильмов')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.slow
    def test_get_movies_with_wrong_filters(self, common_user):
        params = {"pageSize": DataGenerator.generate_random_negative_number(), "page": DataGenerator.generate_random_negative_number(), "locations": DataGenerator.generate_random_city()}

        with allure.step('Запросить фильмы с отрицательными page и pageSize'):
            common_user.api.movies_api.get_movies(expected_status=400, params=params)

    @allure.title('Создание фильма без авторизации')
    @allure.story('Проверка доступа к созданию фильма для неавторизованного пользователя')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_create_movie_being_unauthenticated_user(self, unauthenticated_api_manager, test_movie_info):
        with allure.step('Отправить запрос на создание фильма без авторизации'):
            unauthenticated_api_manager.movies_api.create_movie(test_movie_info, expected_status=401)

    @allure.title('Создание фильма пользователем без прав администратора')
    @allure.story('Проверка прав доступа к созданию фильма')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    @pytest.mark.slow
    def test_create_movie_being_user_without_administrator_rights(self, common_user, test_movie_info):
        with allure.step('Отправить запрос на создание фильма под обычным пользователем'):
            common_user.api.movies_api.create_movie(test_movie_info, expected_status=403)

    @allure.title('Создание дубликата фильма')
    @allure.story('Проверка защиты от создания фильма с существующим названием')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_create_duplicate_movie(self, super_admin, created_movie, test_movie_info):
        with allure.step('Подготовить данные с названием уже существующего фильма'):
            new_movie = test_movie_info.copy()
            new_movie['name'] = created_movie.name

        with allure.step('Отправить запрос на создание фильма с занятым названием'):
            super_admin.api.movies_api.create_movie(new_movie, expected_status=409)

    @allure.title('Создание фильма с некорректными данными')
    @allure.story('Проверка валидации данных при создании фильма')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_create_movie_with_wrong_data(self, super_admin, test_wrong_movie_info):
        with allure.step('Отправить запрос на создание фильма с некорректными данными'):
            super_admin.api.movies_api.create_movie(test_wrong_movie_info, expected_status=400)

    @allure.title('Получение информации о несуществующем фильме')
    @allure.story('Проверка ответа для несуществующего фильма')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.slow
    @pytest.mark.regression
    def test_get_not_existing_movie_info(self, common_user, deleted_movie):
        movie_id = deleted_movie.id

        with allure.step(f'Запросить информацию о удалённом фильме с ID {movie_id}'):
            common_user.api.movies_api.get_movie_info(movie_id, expected_status=404)

    @allure.title('Удаление фильма без авторизации')
    @allure.story('Проверка доступа к удалению фильма для неавторизованного пользователя')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_delete_movie_being_unauthenticated_user(self, unauthenticated_api_manager, created_movie):
        movie_id = created_movie.id

        with allure.step(f'Отправить запрос на удаление фильма с ID {movie_id} без авторизации'):
            unauthenticated_api_manager.movies_api.delete_movie(movie_id, expected_status=401)

    @allure.title('Удаление фильма пользователем без прав администратора')
    @allure.story('Проверка прав доступа к удалению фильма')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.slow
    @pytest.mark.regression
    def test_delete_movie_being_user_without_administrator_rights(self, common_user, created_movie):
        movie_id = created_movie.id

        with allure.step(f'Отправить запрос на удаление фильма с ID {movie_id} под обычным пользователем'):
            common_user.api.movies_api.delete_movie(movie_id, expected_status=403)

    @allure.title('Удаление несуществующего фильма')
    @allure.story('Проверка ответа при удалении несуществующего фильма')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_delete_not_existing_movie(self, super_admin, deleted_movie):
        movie_id = deleted_movie.id

        with allure.step(f'Отправить запрос на удаление несуществующего фильма с ID {movie_id}'):
            super_admin.api.movies_api.delete_movie(movie_id, expected_status=404)

    @allure.title('Обновление фильма без авторизации')
    @allure.story('Проверка доступа к обновлению фильма для неавторизованного пользователя')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.regression
    def test_update_movie_being_unauthenticated_user(self, unauthenticated_api_manager, created_movie, test_part_movie_info):
        movie_id = created_movie.id

        with allure.step(f'Отправить запрос на обновление фильма с ID {movie_id} без авторизации'):
            unauthenticated_api_manager.movies_api.update_movie(movie_id, test_part_movie_info, expected_status=401)

    @allure.title('Обновление фильма пользователем без прав администратора')
    @allure.story('Проверка прав доступа к обновлению фильма')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.slow
    @pytest.mark.regression
    def test_update_movie_being_user_without_administrator_rights(self, common_user, created_movie, test_part_movie_info):
        movie_id = created_movie.id

        with allure.step(f'Отправить запрос на обновление фильма с ID {movie_id} под обычным пользователем'):
            common_user.api.movies_api.update_movie(movie_id, test_part_movie_info, expected_status=403)

    @allure.title('Обновление несуществующего фильма')
    @allure.story('Проверка ответа при обновлении несуществующего фильма')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_update_not_existing_movie(self, super_admin, deleted_movie, test_part_movie_info):
        movie_id = deleted_movie.id

        with allure.step(f'Отправить запрос на обновление несуществующего фильма с ID {movie_id}'):
            super_admin.api.movies_api.update_movie(movie_id, test_part_movie_info, expected_status=404)

    @allure.title('Обновление фильма с некорректными данными')
    @allure.story('Проверка валидации данных при обновлении фильма')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    def test_update_movie_with_wrong_data(self, super_admin, created_movie, test_wrong_part_movie_info):
        movie_id = created_movie.id

        with allure.step(f'Отправить запрос на обновление фильма с ID {movie_id} некорректными данными'):
            super_admin.api.movies_api.update_movie(movie_id, test_wrong_part_movie_info, expected_status=400)

    @allure.title(
        'Фильтрация списка фильмов: minPrice={minPrice}, maxPrice={maxPrice}, locations={locations}, genreId={genreId}')
    @allure.story('Корректность фильтрации списка фильмов по параметрам')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.slow
    @pytest.mark.parametrize('minPrice,maxPrice,locations,genreId', [(100, 500, 'MSK', 1),
                                                                     (250, 710, 'SPB', 2),
                                                                     (320, 950, "SPB", 3)],
    ids=["First_set_of_tests,", "Second_set_of_tests,", "Third_set_of_tests,"])
    def test_get_filtered_list_of_movies(self, minPrice, maxPrice, locations, genreId, common_user):
        params = {"minPrice": minPrice, "maxPrice": maxPrice, "locations": locations, "genreId": genreId}

        with allure.step('Запросить фильмы с заданными фильтрами'):
            response = common_user.api.movies_api.get_movies(params=params)
            response_data = MoviesResponse(**response.json())

        with allure.step('Проверить, что каждый фильм соответствует фильтрам'):
            for movie_poster in response_data.movies:
                assert movie_poster.price >= minPrice
                assert movie_poster.price <= maxPrice
                assert movie_poster.location == locations
                assert movie_poster.genreId == genreId

    @allure.title('Удаление фильма с некорректным ID: {id}')
    @allure.story('Проверка ответа при удалении фильма с несуществующим или некорректным ID')
    @allure.severity(allure.severity_level.NORMAL)
    @pytest.mark.regression
    @pytest.mark.parametrize('id', [-34, 'movie_id', 1.33])
    def test_delete_movie_with_not_existing_id(self, super_admin, id):

        with allure.step(f'Отправить запрос на удаление фильма с ID {id!r}'):
            super_admin.api.movies_api.delete_movie(id, expected_status=404)

    @allure.title('Создание и удаление фильма с проверкой записей в базе данных')
    @allure.story('Согласованность данных фильма между API и базой данных')
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.db
    def test_movie_was_added_and_deleted_from_db(self, super_admin, test_movie_info, db_helper):
        movie_name = test_movie_info['name']

        with allure.step(f'Проверить, что фильм «{movie_name}» отсутствует в базе до создания'):
            assert db_helper.get_movie_by_name(movie_name) is None

        with allure.step('Создать фильм через API'):
            super_admin.api.movies_api.create_movie(test_movie_info, expected_status=201)

        with allure.step("Проверить что фильм был создан в базе данных"):
            assert db_helper.get_movie_by_name(movie_name) is not None

        with allure.step('Проверить, что фильм появился в базе с правильным названием'):
            added_movie = db_helper.get_movie_by_name(movie_name)
            assert movie_name == added_movie.name

        with allure.step('Проверить что фильм сохранен в базе с правильной ценой'):
            assert added_movie.price == test_movie_info["price"]

        with allure.step('Проверить что фильм сохранен в базе с правильной локацией'):
            assert added_movie.location == test_movie_info["location"]

        with allure.step('Проверить что фильм сохранен в базе с правильным идентификатором жанра'):
            assert added_movie.genre_id == test_movie_info["genreId"]

        with allure.step('Проверить что фильм сохранен в базе с правильным значениеи Published'):
            assert added_movie.published == test_movie_info["published"]

        movie_id = added_movie.id
        with allure.step(f'Удалить фильм с ID {movie_id} через API'):
            super_admin.api.movies_api.delete_movie(movie_id)

        with allure.step('Проверить, что фильм удалён из баз данных'):
            assert db_helper.get_movie_by_id(movie_id) is None















